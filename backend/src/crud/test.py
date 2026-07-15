import os

user_folder = f"..\\uploads\\user_8"
if os.path.exists(user_folder):
    print("正常触发删除文件夹")
else:
    print("false")