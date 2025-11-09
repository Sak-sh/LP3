from tkinter import *
from PIL import Image, ImageDraw, ImageFont, ImageTk
import random, string

def random_text(length=5):
    return ''.join(random.choice(string.ascii_uppercase + string.digits) for _ in range(length))

def generate_captcha(text):
    img = Image.new('RGB', (200, 80), 'white')
    d = ImageDraw.Draw(img)
    font = ImageFont.load_default()

    # Draw random lines
    for _ in range(8):
        x1, y1 = random.randint(0, 200), random.randint(0, 80)
        x2, y2 = random.randint(0, 200), random.randint(0, 80)
        d.line((x1, y1, x2, y2), fill=(150, 150, 150), width=1)

    # Draw text
    for i, ch in enumerate(text):
        x = 20 + i * 30
        y = random.randint(15, 35)
        d.text((x, y), ch, fill=(0, 0, 0), font=font)

    # Add noise dots
    for _ in range(100):
        d.point((random.randint(0, 200), random.randint(0, 80)), fill=(0, 0, 0))

    return img

def new_captcha():
    global captcha_text, img_tk
    captcha_text = random_text()
    img = generate_captcha(captcha_text)
    img_tk = ImageTk.PhotoImage(img)
    captcha_label.config(image=img_tk)
    entry.delete(0, END)
    result_label.config(text="")

def verify():
    user = entry.get().strip().upper()
    if user == captcha_text:
        result_label.config(text="✅ Correct! Closing window...", fg="green")
        root.after(1500, root.destroy)
    else:
        result_label.config(text="❌ Wrong! Try again.", fg="red")
        new_captcha()

# Setup window
root = Tk()
root.title("CAPTCHA Verification")
root.configure(bg="white")

captcha_text = random_text()
img = generate_captcha(captcha_text)
img_tk = ImageTk.PhotoImage(img)

Label(root, text="Enter the CAPTCHA below:", bg="white", font=("Arial", 12)).pack(pady=5)
captcha_label = Label(root, image=img_tk, bg="white")
captcha_label.pack(pady=10)

entry = Entry(root, justify='center', font=("Arial", 14))
entry.pack(pady=5)

Button(root, text="Verify", command=verify, bg="#b3e6ff").pack(pady=5)
result_label = Label(root, text="", bg="white", font=("Arial", 12))
result_label.pack(pady=5)

root.mainloop()
