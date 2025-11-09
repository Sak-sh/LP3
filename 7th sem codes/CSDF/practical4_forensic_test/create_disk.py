with open("C:\\Users\\nkolh\\OneDrive\\Desktop\\7th sem codes\\CSDF\\forensic_test\\disk.img", "wb") as f:
    # Add some random bytes (simulating empty sectors)
    f.write(b'\x00' * 1024)
    # Append a small JPEG file (simulate a deleted file)
    with open("C:\\Users\\nkolh\\OneDrive\\Desktop\\7th sem codes\\CSDF\\forensic_test\\test.jpeg", "rb") as img:
        f.write(img.read())
    # Add more random bytes
    f.write(b'\x00' * 1024)

print("Fake disk image created successfully as disk.img")
