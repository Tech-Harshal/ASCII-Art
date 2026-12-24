import sys
import cv2
import numpy as np
import pygame

VIDEO = sys.argv[1] if len(sys.argv) > 1 else "eyes.mp4"
COLS = 160                      # more = finer detail, but slower
CELL_W, CELL_H = 11, 16          # size of one character on screen
CHARS = " .-=+*x%#@"            # dark -> bright
RADIUS = 20                    # how far the cursor reaches, in pixels
PULL = 0.7                      # 0 = no pull, 1 = right onto the cursor
INTRO = 2                     # seconds for the dots to assemble

def load_frames(path):
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    step = max(1, round(fps / 30))
    frames, colors, i = [], [], 0
    while len(frames) < 900:    # about 30 seconds is plenty
        ok, frame = cap.read()
        if not ok:
            break
        if i % step == 0:
            h, w = frame.shape[:2]
            rows = max(1, int(COLS * h / w * CELL_W / CELL_H))
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            frames.append(cv2.resize(gray, (COLS, rows), interpolation=cv2.INTER_AREA))
            small = cv2.resize(frame, (COLS, rows), interpolation=cv2.INTER_AREA)
            hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV).astype(float)
            hsv[..., 1] = np.clip(hsv[..., 1] * 1.4, 0, 255)          # richer colour
            hsv[..., 2] = np.clip(hsv[..., 2] * 0.7 + 80, 0, 255)     # brighter
            rgb = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
            colors.append(rgb // 32 * 32 + 16)                        # fewer shades = faster
        i += 1
    cap.release()
    if not frames:
        sys.exit(f"Could not read '{path}'. Put the video next to this script.")
    stack = np.stack(frames)
    lo, hi = np.percentile(stack, (2, 98))
    norm = np.clip((stack - lo) / max(hi - lo, 1), 0, 1)
    return (norm * (len(CHARS) - 1)).round().astype(int), np.stack(colors), fps / step

def main():
    frames, colors, fps = load_frames(VIDEO)
    _, rows, cols = frames.shape
    size = (cols * CELL_W, rows * CELL_H)
    if sys.platform == "win32":     # use the real screen resolution
        import ctypes
        ctypes.windll.user32.SetProcessDPIAware()
    pygame.init()
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    sw, sh = screen.get_size()
    scale = min(sw / size[0], sh / size[1])     # fit everything, crop nothing
    view = (int(size[0] * scale), int(size[1] * scale))
    left, top = (sw - view[0]) // 2, (sh - view[1]) // 2
    canvas = pygame.Surface(size)
    pygame.display.set_caption("ASCII video (Esc to quit, R to replay)")
    font = pygame.font.SysFont("consolas,couriernew,monospace", CELL_H + 2, bold=True)
    cache = {}                  # each (character, colour) is drawn once
    yy, xx = np.mgrid[0:rows, 0:cols]
    target = np.stack([xx.ravel() * CELL_W, yy.ravel() * CELL_H], 1).astype(float)
    start = np.random.rand(rows * cols, 2) * size
    offset = np.zeros((rows * cols, 2))
    clock, t = pygame.time.Clock(), 0.0
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                return
            if e.type == pygame.KEYDOWN and e.key == pygame.K_r:
                t = 0.0
        p = min(t / INTRO, 1.0)
        ease = 1 - (1 - p) ** 3
        pos = start + (target - start) * ease
        n = int(max(t - INTRO, 0) * fps) % len(frames)
        idx = frames[n].ravel()
        goal = np.zeros_like(offset)
        if pygame.mouse.get_focused():
            mouse = (np.array(pygame.mouse.get_pos()) - (left, top)) / scale
            away = mouse - pos
            dist = np.linalg.norm(away, axis=1, keepdims=True)
            goal = away * np.clip(1 - dist / RADIUS, 0, 1) * PULL
        offset += (goal - offset) * 0.18        # smooth follow and spring back
        canvas.fill((8, 8, 8))
        batch = []
        cols_now = colors[n].reshape(-1, 3).tolist()
        for i, c, xy in zip(idx.tolist(), cols_now, (pos + offset).tolist()):
            if i:
                key = (i, *c)
                if key not in cache:
                    cache[key] = font.render(CHARS[i], True, c)
                batch.append((cache[key], xy))
        canvas.blits(batch, doreturn=False)
        screen.fill((8, 8, 8))
        screen.blit(pygame.transform.smoothscale(canvas, view), (left, top))
        pygame.display.flip()
        t += clock.tick(30) / 1000

if __name__ == "__main__":
    main()