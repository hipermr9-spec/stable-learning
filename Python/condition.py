var1 = "Hello, World!"
var2 = "Welcome to Python programming."
var3 = "Let's learn together."

# Set var1 and vae 2 to "" ( Empty )
setattr(__import__(__name__), 'var1', "")
setattr(__import__(__name__), 'var2', "")

# Check if var1 and var2 are empty
if var1 == "" and var2 == "":
    print("Both var1 and var2 are empty.")
else:
    print(var1, var2, var3)

# End Of Lesson.