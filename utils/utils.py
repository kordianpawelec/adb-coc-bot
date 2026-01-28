import time
import numpy as np
import cv2 as cv
import os
import time
COEF = 0.7

def try_with_timeout(max_retries=5, intervals=3):
    def decorator(func):
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_retries - 1:
                        raise TimeoutError(f"Failed after {max_retries} attempts: {str(e)}")
                    time.sleep(intervals)
        return wrapper
    return decorator

def img_load(img_path):
    return cv.cvtColor(np.array(cv.imread(img_path)), cv.COLOR_BGR2GRAY)

def timer(func):
    def wrapper(*args, **kwargs):
        print(f'starting {func.__name__}')
        start = time.monotonic()
        result = func(*args, **kwargs) 
        print(f'{func.__name__} ran for {time.monotonic() - start:.2f} seconds')
        return result
    return wrapper

def detect_object(img, screen_img, amount=1):
    try:
        screen_img_bw = cv.cvtColor(np.array(screen_img), cv.COLOR_BGRA2GRAY)
        result = cv.matchTemplate(screen_img_bw, img, cv.TM_CCOEFF_NORMED)
        matches: list[tuple[int, int]] = []
        counter = 0
        while counter < amount:
            _, max_val, _, max_loc = cv.minMaxLoc(result)
            if max_val < COEF:
                break
            x, y = max_loc
            counter += 1
            if (x, y) in matches and counter < 20:
                result[y, x] = -1.0
                continue
            matches.append((x, y))
            result[y, x] = -1.0
        return matches if matches else None
            
    except IOError as e:
        print('io error', e)


def imgs():
    images = {}
    img_list = os.listdir('imgs')

    for picture in img_list:
        images[picture] = img_load(os.path.join('imgs', picture))
    
    print([images.keys()])
    return images