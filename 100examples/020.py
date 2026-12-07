# 题目：一球从 100 米高度自由落下，每次落地后反跳回原高度的一半；
#       再落下，求它在第 10 次落地时共经过多少米，第 10 次反弹多高。
#
# 原示例的写法有误：high 初始给了 200，循环里先 high/=2 再加到 total，
# 等于把第一次反弹多算了一次，总路程会偏大。
# 下面按物理过程逐次累加，并同时打印每次反弹高度。
height = 100.0          # 初始高度
total = height          # 第一次落地已走过 100 米
bounce = height / 2     # 第一次反弹高度

for i in range(1, 11):
    # 第 i 次落地后反弹，当前反弹高度
    print(f'第{i}次反弹高度：{bounce}')
    if i == 10:
        break
    # 第 i+1 次落地：上升 bounce、下降 bounce
    total += bounce * 2
    bounce /= 2

print('第10次落地时共经过：', total)
print('第10次反弹高度：', bounce)
