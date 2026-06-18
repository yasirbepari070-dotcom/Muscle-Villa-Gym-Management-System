start = int(input("Enter start of range: "))
end = int(input("Enter end of range: "))
num = int(input("Enter the digit to check: "))
count = 0
for i in range(start, end + 1):
    temp = i  
    while temp > 0:
        d = temp % 10
        if d == num:
            count += 1 
        temp = temp // 10
print("From the range",start,"to",end,"the number",num,"is repeated :",count,"times")

