import sys as _sys

# ---- 交互式辅助 ----
# python 071.py          -> 与原示例一致，等待键盘输入
# python 071.py --demo   -> 用脚本内置的示例输入自动跑完（便于批量校验 / CI）
_DEMO = _sys.argv[1:] == ['--demo']
_DEMO_INPUTS = ['1', 'tom', '80', '90', '85', '2', 'amy', '70', '75', '88', '3', 'bob', '60', '65', '90']


def _prompt(tip=''):
    if _DEMO:
        value = _DEMO_INPUTS.pop(0) if _DEMO_INPUTS else ''
        print('{}{}'.format(tip, value))
        return value
    return input(tip)


N = 3
#stu
# num : string
# name : string
# score[4]: list
student = []
for i in range(N):
    student.append(['','',[]])
 
def input_stu(stu):
    for i in range(N):
        stu[i][0] = _prompt('input student num:\n')
        stu[i][1] = _prompt('input student name:\n')
        for j in range(3):
            stu[i][2].append(int(_prompt('score:\n')))
 
def output_stu(stu):
    for i in range(N):
        print ('%-6s%-10s' % ( stu[i][0],stu[i][1] ))
        for j in range(3):
            print ('%-8d' % stu[i][2][j])
 
if __name__ == '__main__':
    input_stu(student)
    print (student)
    output_stu(student)
