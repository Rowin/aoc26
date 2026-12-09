import math

with open("input_08.txt", "r") as f:
    SEED = f.readline().strip().split(": ")[1]
    password_start = int(f.readline().strip().split(": ")[1])
    password_length = int(f.readline().strip().split(": ")[1])

def get_seed_position(position: int) -> int:
    if position <= len(SEED):
        return position
    
    dk = position - len(SEED)
    n = math.ceil((math.sqrt(1+8*dk) - 1)/2)
    return get_seed_position(n*(n+3)//2 - dk)

def get_password(start: int, length: int):
    password = ""
    for p in range(start, start + length):
        password += SEED[get_seed_position(p)-1]

    return password

print(f"The password is {get_password(password_start, password_length)}")
print(f"The CORRECT password is {get_password(password_start+100_000_000_000_000, password_length)}")