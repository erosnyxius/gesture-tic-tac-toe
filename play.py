import cv2
import mediapipe as mp
import numpy as np
import time


# Screen & timing configuration
WIDTH, HEIGHT = 1280, 720
MOVE_HOLD_TIME = 1.0
RESET_HOLD_TIME = 2.0


# Colors (BGR)
GRID_COLOR = (80, 80, 80)
X_COLOR = (225, 170, 167)
O_COLOR = (159, 229, 193)
UI_COLOR = (0, 140, 255)
RESET_FILL_COLOR = (0, 0, 255)
TEXT_COLOR = (255, 255, 255)
WIN_TEXT_COLOR = (0, 255, 0)


# MediaPipe hand setup
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

mp_draw = mp.solutions.drawing_utils
landmark_style = mp_draw.DrawingSpec(color=(0, 255, 255), thickness=3, circle_radius=3)
connection_style = mp_draw.DrawingSpec(color=UI_COLOR, thickness=3)


# Game state
board = [0] * 9
current_player = 1
active_box = -1
hover_start_time = 0


# Reset button
reset_area = ((WIDTH // 2 - 100, 10), (WIDTH // 2 + 100, 70))
reset_start_time = 0


def check_winner(b):
    winning_sets = [
        [0, 1, 2], [3, 4, 5], [6, 7, 8],
        [0, 3, 6], [1, 4, 7], [2, 5, 8],
        [0, 4, 8], [2, 4, 6]
    ]

    for s in winning_sets:
        if b[s[0]] == b[s[1]] == b[s[2]] != 0:
            return b[s[0]], s

    return 0, None


def detect_gesture(landmarks):
    fingers_up = []

    # Thumb
    fingers_up.append(landmarks[4].x < landmarks[3].x)

    # Other fingers
    for tip, joint in zip([8, 12, 16, 20], [6, 10, 14, 18]):
        fingers_up.append(landmarks[tip].y < landmarks[joint].y)

    thumb_tip = np.array([landmarks[4].x, landmarks[4].y])
    index_tip = np.array([landmarks[8].x, landmarks[8].y])
    ok_distance = np.linalg.norm(thumb_tip - index_tip)

    if fingers_up[1] and fingers_up[2] and not fingers_up[3] and not fingers_up[4]:
        return 1  # X (Peace sign)

    if ok_distance < 0.05:
        return 2  # O (OK sign)

    return 0


cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, WIDTH)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, HEIGHT)

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        break

    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    # Draw grid
    for i in range(1, 3):
        cv2.line(frame, (i * WIDTH // 3, 0), (i * WIDTH // 3, HEIGHT), GRID_COLOR, 2)
        cv2.line(frame, (0, i * HEIGHT // 3), (WIDTH, i * HEIGHT // 3), GRID_COLOR, 2)

    # Reset button
    (rx1, ry1), (rx2, ry2) = reset_area
    resetting = False

    if reset_start_time > 0:
        elapsed = time.time() - reset_start_time
        fill_width = int((elapsed / RESET_HOLD_TIME) * (rx2 - rx1))
        cv2.rectangle(frame, (rx1, ry1), (rx1 + fill_width, ry2), RESET_FILL_COLOR, -1)

        if elapsed >= RESET_HOLD_TIME:
            board = [0] * 9
            current_player = 1
            reset_start_time = 0

    cv2.rectangle(frame, (rx1, ry1), (rx2, ry2), (200, 200, 200), 2)
    cv2.putText(frame, "NEW GAME", (rx1 + 25, ry1 + 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, TEXT_COLOR, 2)

    # Hand tracking & input
    if results.multi_hand_landmarks:
        for hand in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(
                frame, hand, mp_hands.HAND_CONNECTIONS,
                landmark_style, connection_style
            )

            index_tip = hand.landmark[8]
            x, y = int(index_tip.x * WIDTH), int(index_tip.y * HEIGHT)
            gesture = detect_gesture(hand.landmark)

            # Reset hover detection
            if rx1 < x < rx2 and ry1 < y < ry2:
                if reset_start_time == 0:
                    reset_start_time = time.time()
                resetting = True
                cv2.circle(frame, (x, y), 10, RESET_FILL_COLOR, -1)

            if not resetting:
                reset_start_time = 0

                box_index = (y // (HEIGHT // 3)) * 3 + (x // (WIDTH // 3))

                if 0 <= box_index < 9 and board[box_index] == 0:
                    if gesture == current_player:
                        if active_box == box_index:
                            hold_time = time.time() - hover_start_time
                            cv2.ellipse(
                                frame, (x, y), (45, 45), 0,
                                0, (hold_time / MOVE_HOLD_TIME) * 360,
                                UI_COLOR, 6
                            )

                            if hold_time >= MOVE_HOLD_TIME:
                                board[box_index] = current_player
                                current_player = 3 - current_player
                        else:
                            active_box = box_index
                            hover_start_time = time.time()
                    else:
                        active_box = -1
    else:
        reset_start_time = 0

    # Draw moves
    for i, value in enumerate(board):
        cx = (i % 3) * (WIDTH // 3) + (WIDTH // 6)
        cy = (i // 3) * (HEIGHT // 3) + (HEIGHT // 6)

        if value == 1:
            cv2.line(frame, (cx - 50, cy - 50), (cx + 50, cy + 50), X_COLOR, 12)
            cv2.line(frame, (cx + 50, cy - 50), (cx - 50, cy + 50), X_COLOR, 12)
        elif value == 2:
            cv2.circle(frame, (cx, cy), 60, O_COLOR, 12)

    # Winner display
    winner, combo = check_winner(board)
    if winner:
        line_color = X_COLOR if winner == 1 else O_COLOR

        p1 = (combo[0] % 3 * WIDTH // 3 + WIDTH // 6,
              combo[0] // 3 * HEIGHT // 3 + HEIGHT // 6)
        p2 = (combo[2] % 3 * WIDTH // 3 + WIDTH // 6,
              combo[2] // 3 * HEIGHT // 3 + HEIGHT // 6)

        cv2.line(frame, p1, p2, line_color, 15)

        msg = f"Player {winner} Wins!"
        size = cv2.getTextSize(msg, cv2.FONT_HERSHEY_SIMPLEX, 2, 5)[0]
        cv2.putText(
            frame, msg,
            ((WIDTH - size[0]) // 2, HEIGHT // 2),
            cv2.FONT_HERSHEY_SIMPLEX, 2, WIN_TEXT_COLOR, 5
        )

    cv2.imshow("Tic Tac Toe", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
