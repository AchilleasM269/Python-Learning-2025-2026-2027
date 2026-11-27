# Asking for the X and Y position in each place
X1=int(input("Give me an x1 cordinate: "))
X2=int(input("Give me an x2 cordinate: "))
Y1=int(input("Give me an y1 cordinate: "))
Y2=int(input("Give me an y2 cordinate: "))

# Calculating the distance
Distance=((X2-X1)**2+(Y2-Y1)**2)**0.5
print(f"The distance is {Distance}")