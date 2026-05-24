# Fortran 隐式类型陷阱（VUMAT 调试备忘）

## 危险默认

Fortran 77/90 默认启用 **隐式类型规则**：

```
A-H, O-Z  → REAL
I-N       → INTEGER
```

任何**没有显式声明的变量名**会被自动当成上述类型，**且初值不可信**（编译器可能给 0，也可能给栈垃圾）。这意味着：

> 拼错的变量名不会报错。它只是变成了一个新变量，值是 0 或随机数，悄悄掩盖你的逻辑。

## 典型踩坑

```fortran
real(8) :: damage_d1
...
damage_d1 = props(9)
...
! 50 行之后写错了名字：
yield = fc * (1.d0 - dammage_d1)   ! 拼写错误！
                                    ! dammage_d1 被隐式声明为 real
                                    ! 值为 0，于是 yield = fc 恒成立
                                    ! 损伤永远不进入屈服面，标定完全失败
```

## 强制规则

**每个 subroutine / function 第一行**：

```fortran
implicit none
```

加上之后，所有未显式声明的变量都会触发编译错误，立刻暴露拼写错误。

## 修复后必须立刻重测

> 修了拼写错误之后，旧的"看起来 work 的"曲线不再可信。
> 必须重新跑一遍完整算例，对比修复前后的结果——
> 有时候原本"调好"的参数其实是在补偿这个 bug。

## 检查清单

- [ ] 每个 `subroutine` / `function` 顶部都有 `implicit none`
- [ ] 编译时启用 `-Wimplicit-interface -Wimplicit-procedure`（gfortran）
       或 `/warn:declarations`（ifort）
- [ ] 修完拼写错误后**重新跑基准算例**，不要相信旧标定
