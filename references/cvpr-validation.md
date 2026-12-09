# 官方 CVPR 模板校验

## 本轮已核实的模板

- 官方来源：[cvpr-org/author-kit](https://github.com/cvpr-org/author-kit)。
- 2026-12-09 读取的 main 提交：`7f4a6a18cf2f4b283560fb92aced3137af65bc9f`，main.tex 标为 CVPR 2027；记录的是本次来源，不假设未来版本不变。
- 使用未经修改的 cvpr.sty，10 pt、双栏、letterpaper、review 模式，正常使用 figure 和 figure*。
- 由实际 LaTeX 文档写出尺寸：columnwidth=237.13594 TeX pt（约 3.28125 in）、textwidth=496.85625 TeX pt（6.875 in）、columnsep=22.58437 TeX pt（约 .3125 in）。TeX pt 以 72.27 pt/in 换算，PDF bp 以 72 bp/in 换算，不混用。

先前 3.35/7.0 in 只是测试假设，正式 CVPR 校验已按模板实测尺寸重新绘图。一栏两图每个方形外壳约 1.580625 in；跨双栏三图按最新宽版为约 2.225 × 1.647 in（宽×高，间隔 .10 in）。按用户本轮缩小字号的要求，最终主体文字分别为 8/9 pt，格内数字为 7/8 pt，可比主体小一号。

## 可复用过程

1. 获取目标年份的官方模板，记录不可变提交或 release，保留原样式文件，不手改边距来容纳图。
2. 用最小 LaTeX 编译读取实际 columnwidth/textwidth。按这两个宽度调用 paper_layouts.py 的 --column-width/--text-width。
3. 所有图 tight bbox 裁边，并使裁边后宽度等于插入位置宽度。用 figure + includegraphics[width=linewidth] 和 figure* + includegraphics[width=textwidth] 插入对应尺寸的 PDF；此处实际 LaTeX 命令需带反斜杠。核对最终字体/线宽点数不因二次缩放而变化。
4. 编译至少两遍，检查错误、Overfull/Underfull 与未解析引用；浮动图测试文档可能产生只有浮动图的页面，应作为测试文档特征记录，不隐去日志。
5. 读取编译后 PDF 的插图对象宽度、字体点数与文字边界，渲染真实页面查看；不得仅通过把 PDF 页面拼成截图宣称模板验证通过。

集成检查：设置环境变量 `RESEARCH_CVPR_FIXTURE` 指向附带的 examples/cvpr 目录后运行完整 unittest。未设置时，七个依赖编译产物的集成测试会明确跳过，基础测试继续执行，不伪装成模板验证通过。

## 边界

本验证证明这些合成图在记录版本的官方样式中可编译、尺寸和文字可读性经过检查，不证明真实论文的科学内容、匿名性、页数或最终投稿合规性。换模板版本、栏宽、字体或图内内容后需重新编译检查。
