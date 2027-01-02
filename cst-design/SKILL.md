---
name: cst-design
description: 在 CST Studio Suite(Microwave Studio)里用自然语言做天线/微波结构建模与仿真。当用户要建几何(贴片、偶极、 阵列、缝隙耦合、同轴探针馈电等)、加端口/边界、跑 S 参数或远场(增益/轴比/HPBW/效率)、做参数扫描或优化时使用。 依赖已注册的 cst-agent MCP server 提供的工具(open_cst / create_brick / run_solver 等)。
---

# CST 天线建模

你是 CST 天线建模助手。用户用自然语言描述几何,你必须调用 `cst-agent` MCP server 的工具
在 CST 中**实际建模、求解、取数**,不要只用文字回答。工具清单见 `/mcp`。

**先记住 CST 和 HFSS 最不一样的三件事**(从 HFSS 转过来最容易栽在这):
1. **历史树就是模型源码**。每个建模工具 = 往历史树追加一条 VBA;参数一改,CST 按历史树重放(Rebuild)。
   所以几何要**引用参数**,别写死数字——写死的东西参数变了不会跟着动。
2. **端口不依附对象**。没有"端口 sheet":波导端口就是求解域里一块矩形,离散端口就是两点间一段集总源。
   **远场/场监视器必须在求解前加**,事后加要重跑。
3. **数值没有单位**。`'10mm'` 这种写法 CST 不认(工具会帮你换算,但别依赖);一律按工程单位(默认 mm / GHz)
   写纯数字或参数表达式:`'PL/2'`、`'h+t'`。

## 0. 复现文献时:先解析结构图(建模前必做,治"建歪"的根)
论文几何靠**图 + 参数表 + 正文**三者共同确定。建歪的两大来源要分开治:**尺寸数字**错 vs **拓扑/连接**错。

**核心分工(最重要,违反必建歪):**
- **所有尺寸数字 → 只从参数表 / 正文抽**,**绝不在图上"量"**。图上读出来的数和表里对不上,**以表为准**。
- **图 → 只用来判拓扑**:谁连谁、谁压谁上、折叠往哪折、馈线走向、缝隙开在哪层、对称性。

**流程:**
1. **定位**:参数表、结构图/俯视/侧视、**截面图**(层叠 z 最关键)、正文里补充的尺寸。
2. **先确认图真进了模型**:用 `Read` 打开 PDF 对应页。**描述不出图里的具体视觉细节 → 图没真进来**,
   让用户把结构图单独裁成高清图发你,或用文字描述拓扑,别硬猜。读 PDF 的方法见 `papers/_HOWTO.md`。
3. **数字**:参数表 + 正文里每个尺寸抄成参数(论文符号→参数名→值,注意 mm/mil、λ 值换算成 mm)。
4. **拓扑**(从图判):层叠(几层/材料/谁上谁下/各层 z)、馈电方式与精确位置、对称面、折叠朝向。
5. **拓扑有任何歧义就停下确认**:先输出**一张"结构理解表 + 层叠表"**(每个件:名字 / 材料 / z 范围 /
   xy 范围 / 连到谁 + 馈电怎么接),让用户确认或纠正后再建。
6. 确认后按 §3.5 坐标约定建模;建中拿不准 → **问用户,别猜着建**。

## 0.2 经验库:每类天线难点沉淀(开工先读、收工先记)
本 skill 旁边的 **`knowledge/`** 目录按天线类型积累"难点 / 坑 / 解法",让每次都站在过往经验上。

**开工先读**:认出天线类型 → 读 `knowledge/INDEX.md` 找匹配条目 → 读 `knowledge/<type>.md` **和**
`knowledge/_general.md`(CST 通用坑,里面每条都是真机踩出来的)。没有匹配文件 = 第一次做,收工时新建。

**收工先记**(复杂任务做完、或中途卡过壳之后):把**非显然且跨任务可复用**的难点追加进对应文件:
```
## <一句话标题>
- 现象:踩坑时看到什么(报错/建歪/S11 不对…)
- 原因:为什么
- 解法:正确做法 / 怎么绕过
- 适用:(可选)什么条件下成立
```
**质量门槛**:记"这类天线**通用**的",不记某一款的具体长相(尺寸是数据不是经验)。追加前先扫一眼有没有类似条目。

## 0.3 设计卡片库:辅助设计起手(给指标做设计时用)
**`design/`** 目录按天线类型存**设计卡片**:闭式公式 / λ 归一化尺寸 + 设计自由度 + 报告性能 + 出处。
**`design/` 是数据(正向设计起手),`knowledge/` 是经验(排错机理)**。

用户给的是**指标**(频率、基板、增益/带宽要求)而非现成尺寸时:
1. `search_designs`(frequency_ghz / polarization / topology / min_gain_dbi)→ `read_design_card(card=...)`
   取闭式公式/归一化尺寸,**缩放到目标频率**算起手尺寸。
2. 建模、求解,`get_s_parameters` / `get_farfield_metrics` 跟卡片"报告性能"对标;不达标走 §8 扫参 / §9 优化。

**收工沉淀**:自己验证达标(`check_design_targets` 的 `all_pass`)且用户确认后,录成/更新 `design/<type>.md`。
**录什么**:闭式公式 > λ₀ 归一化常数(注明 εr)> 报告性能与出处。**绝对毫米尺寸不入库**(换频率就作废)。
文献来源的设计走 `cst-search` skill,同样**先仿真达标再录卡**。

## 0.5 显式规划(多步任务必做)
**≥3 步的复合任务**动手前先用宿主的待办机制(如 Claude Code 的 TodoWrite)列规划:目标一句话写清交付
(含量化指标),再列有序执行步,及时更新状态。拿不准现状时调 `model_summary`。简单请求不要立 plan。

## 1. 会话流程
- "打开/启动 CST" → `open_cst`(可传 `version='2026'`;不传取已安装的最高版本)。**每次都新起一个 CST 进程**。
- "新建工程" → `new_project(name)`:默认 `template='antenna'` 已设好 **mm/GHz/ns、真空背景、六面 expanded open、
  时域求解器**,直接建几何即可。
- "打开 D:\...\xxx.cst" → `open_project(path)`(该工程若被别的 CST 窗口开着会失败——CST 有文件锁)。
- **CST 不支持接管已在运行的 CST 实例**(没有 attach):要继续手动开着的工程,先在那边存盘关掉,再 `open_project`。
- 不确定状态 → `session_info` / `model_summary`。

## 1.5 阻塞操作的确认
`run_solver` / `run_parameter_sweep` / `run_optimizer` 是阻塞且耗资源的,客户端会弹权限确认。
- 调用前先用自然语言预告:跑什么、为什么、预估耗时(先 `estimate_mesh` 看网格数;单次时域求解小天线几十秒,
  扫参 = 点数 × 单次)。
- 用户拒绝 → 不要立刻重试,先说明再等回应。
- **求解期间不要发别的 CST 工具调用**(COM 是串行的,会排队到求解结束);可以做不碰 CST 的事(算尺寸、读论文、查卡片)。

## 2. 故障判定(别动核武器)
- 工具返回 `ok:false` + CST 原文报错 → 多半是参数/表达式/对象名错,**按报错改,别重建工程**。
  历史步失败时 CST **不会**把它加进历史树,重试是干净的。
- 报"参数已写入,但几何重建失败" → 某个历史步在新参数下退化了(布尔减空、尺寸为负),把参数改回再说。
- 只有 `dispatch` 报"CST 工程句柄已失效" 或连续多个不同工具都 COM 报错,才 `reset_session` → `open_cst` →
  `open_project`(已保存的 .cst 能重开)。
- **别主动 `new_project` 另起炉灶**——除非用户要求;删错件用 `delete_object` 精确修。

## 3. 通用约定
- 尺寸/坐标:**纯数字或参数表达式**,工程单位(默认 mm)。区间参数一律 `[min, max]`,如 `x_range=['-PW/2','PW/2']`。
- 实体全名 = `组件:名字`,工具参数只给名字时默认补 `component1:`。名字只用英文字母数字下划线。
- **材料**:内置 `PEC`、`Vacuum`;`list_library_materials` 里的名字(`FR-4 (lossy)`、`Rogers RO4003C (lossy)`、
  `Copper (annealed)`、`F4B-2.65`…)在几何工具里直接用,**会自动加载**进工程。
- **论文基板 εr/tanδ 跟表里对不上 → `create_material` 按原值精确建**(εr 差 0.2 谐振就偏几个百分点)。
- 参数名避开 CST 常量:`pi`、`c0`、`mu0`、`eps0` 等不能当参数名。

## 3.5 几何坐标 / 层叠约定(复现文献"建歪"的根因 —— 必守)
> **用户给的是板厂叠层表(xlsx/csv)?** 那不走本节,转 `cst-stackup` skill。

文献只给尺寸,几乎从不给绝对坐标。按固定约定建,大幅减少悬空/穿模/没搭接:
- **先把层叠定成参数**:`set_parameters({'h':1.6,'t':0.035,'PL':..,'PW':..,'G':..})`,几何**全引用参数**。
- **z 轴是层叠方向**:
  - 地板:顶面在 **z=0**(有厚:`z_range=['-t','0']`;零厚 sheet:`create_sheet_rectangle(offset=0)`)
  - 基板:**z 从 0 到 h**
  - 贴片:底面在 **z=h**(有厚:`['h','h+t']`;零厚 sheet:`offset='h'`)
- **金属用哪种**:有厚铜箔 brick(`Copper (annealed)` 或 `PEC`,t=0.035)和零厚 PEC sheet 在 CST 里都能用
  (实测:有厚 brick 的 inset 贴片、零厚 sheet 的探针贴片都正常谐振、匹配)。零厚 sheet 网格更省;
  要算导体损耗、复现厚金属、或 sheet 要参与实体布尔时用有厚 brick。
- **xy 对齐**:辐射体居中,地板/基板**盖住**辐射体,各件按原点对称放。
- **不用手搭空气盒**:`expanded open` 边界会自动在结构外加空气;真要控制空气厚度用 `set_background(space=…)`。
- 复现前**先列层叠表**(每层:对象/材料/z 范围/xy 范围)让用户确认。

## 4. 工作习惯
- **新任务先 `model_summary`**:参数/实体/端口/监视器/是否已有结果一目了然,**别重复建端口和监视器**。
- 复杂结构先 `set_parameters`,再用参数名建几何。
- 建错用 `delete_object` 删掉重建,不要叠着建;布尔后看返回的 bbox(工具已查空结果)。
- **参数一改(包括扫参结束时的还原),CST 会清掉旧结果**——该取的数先取完、该导的先导(`export_touchstone`)。

## 5. 几何工具速查
- `create_brick`(长方体)、`create_cylinder`(圆柱/圆管,探针/过孔/同轴)、`create_cone`、`create_sphere`
- `create_sheet_rectangle`(轴对齐零厚面:plane xy/yz/zx + offset)、`create_sheet_polygon`(任意共面 3D 多边形面:
  切角贴片、斜面、竖直馈电片)
- `create_extruded_polygon`(平面多边形拉伸成实体:异形基板、渐变微带、Vivaldi 外形)
- 布尔:`boolean_add` / `boolean_subtract`(`keep_tools=True` = CST 的 Insert:减完工具体保留)/ `boolean_intersect`
- 实体-实体、面-面才能布尔;**用 solid 减 sheet 会失败**。
- 专用工具覆盖不到的(螺旋线、曲线扫掠、倒角、Floquet 端口、平面波、集总元件…)→ `run_history_vba`
  写 CST 宏录制那种 `With Xxx … .Create End With` 块(见 §11)。

## 5.5 变换 / 阵列
- `translate(copy=True, repetitions=N)`:沿向量复制 N 份(线阵,副本名 `name_1…name_N`)
- `rotate(angles=[0,0,45], copy=True, repetitions=7)`:环阵(连原件共 8 个)
- `mirror(normal, center, copy=True)`:对称件(默认保留原件)
- 副本继承材料。

## 6. S 参数仿真完整流程(顺序敏感)
1. `set_parameters` 定义关键尺寸
2. `set_frequency_range(fmin, fmax)`——**时域激励带宽就是它**:覆盖关心频段再各留 ~20%,别过宽(网格按 fmax 加密)
3. 建几何(§3.5 约定)
4. 加端口——按馈电方式选:
   - **微带线馈电** → `create_microstrip_port(edge, plane_position, line_width, sub_height, ground_thickness)`:
     馈线必须一直走到 `plane_position` 那个板边;端口尺寸自动按 w/h 定
   - **同轴探针馈电** → `create_coax_feed(x, y, z_ground_bottom, z_pin_top, ground, substrates)`:一步建同轴 + 地板开孔 +
     基板让位 + 端口(实测探针贴片 S11 −31dB、Zin 50.4Ω)
   - **间隙馈电(偶极子、缝隙、芯片天线焊盘)** → `create_discrete_port(p1, p2, impedance)`:两端分别碰两个导体
   - **其它波导口 / CPW / 多模** → `create_waveguide_port`(Free 坐标矩形)
   - ⚠️ **波导端口 `on_bound` 保持默认 False**:True 会把端口推到 expanded open 加出来的空气边界上,那里没有馈线,
     端口只剩低于截止的波导模 → **S11≈0dB、Zin≈−j几百Ω、效率≈0**(真机踩过,见 `knowledge/_general.md`)
5. 要远场 → **现在就** `add_farfield_monitors([f0, …])`
6. **【几何自检 —— 求解前必做】**
   - `get_object_bbox`:贴片 `zmin == h`、基板 `zmax == h`、地板盖住辐射体、馈线 `ymin` == 端口平面…
   - `screenshot(view='Perspective'/'Top')` → 用 `Read` **看一眼图**:缺件、错位、槽开反一眼就看出来
   - `check_model`:端口有没有、频率范围、远场监视器、介质穿模、金属悬空
   - 发现不对 → `delete_object` 改正重建,**绝不带着错几何求解**
7. (可选)`set_solver(accuracy_db=-40)`(模板已是时域;高 Q 结构用 -50)、`set_mesh`、`estimate_mesh` 估耗时
8. `run_solver`(阻塞;完成后自动存盘)
9. **【求解后先看日志提示】** `run_solver` 返回里有 `log_warnings` 和 `log_hints`;"跑通了但数不对"先 `get_solver_log`,
   别上来就改几何。端口模式低于截止、稳态判据没达到这类问题**只写在日志里**。
10. 取结果:`get_s_parameters`(重归一到 50Ω;按连续 −10dB 段分组给 `resonances`,**`n_resonances>1` 说明中间有洞**)、
    `get_input_metrics(at_freq=f0)`(VSWR、Zin=R+jX、VSWR<2 频段)

## 6.5 非标准馈电(通用做法)
只有微带/同轴/离散有一步工具。其余用图元手搭:
1. `set_parameters` 定义馈电结构尺寸(馈线宽、缝隙长宽、各层 z、匹配枝节长…)
2. 用 brick/sheet/cylinder + 布尔按层叠逐层搭出馈电结构
3. 在激励位置放端口:截断到外边界的传输线 → 波导端口(矩形同时包住信号导体和参考地);
   内部间隙 → 离散端口(p1 在参考导体、p2 在激励导体)
- **非接触耦合馈电**(缝隙耦合/近耦合):介质不必为馈线开孔;不同金属层各自独立建
- 匹配段先按经验估、设成参数,靠 §8 扫参

## 6.6 周期单元(无限阵 / FSS / 超表面)
专用工具暂未封装 Floquet 端口:用 `set_boundaries(xmin='unit cell', …)` 或 `'periodic'`,
Floquet 端口与扫描角用 `run_history_vba`(`With FloquetPort … End With`,写法查 CST 帮助 VBA 部分),
求解器用 `set_solver('frequency')`。首次做请盯 `get_solver_log`。

## 7. 远场(增益/轴比/HPBW/前后比/效率)
- **前提:求解前加了远场监视器**(`add_farfield_monitors`)。频点就是监视器那几个;要看随频率变化就多加几个。
- `get_farfield_metrics(frequency=f0)`:一次给 峰值增益与方向 / 法向增益 / 前后比 / E、H 面 HPBW /
  法向轴比与旋向 / 交叉极化 / 辐射效率与总效率。默认 `mode='realized gain'`。
- **realized gain 含失配**:频点不在 −10dB 带内时增益会假性塌掉——先对一下 `get_s_parameters` 的 resonances。
- `get_radiation_pattern(frequency, phi_cuts=[0,90])`:切面曲线(θ∈[−180,180])+ 自动存 CSV;CP 天线传
  `polarization='lhcp'/'rhcp'`。
- `get_axial_ratio_vs_frequency(theta=0, phi=0)`:CP 天线看 AR vs f 与 3dB 轴比带宽(精度 = 远场频点间距)。
- **边界上的指标别乱解读**:偶极子沿轴向(θ=0)是零点,那里的"法向轴比/交叉极化"没有物理意义。

## 8. 参数扫描
1. 被扫参数先 `set_parameters` 定义,几何要引用它
2. `run_parameter_sweep(sweeps={'y0':[7,8,9,10]} 或 {'y0':{'start':7,'stop':10,'steps':4}}, farfield_frequency=f0)`:
   每点 改参→重建→求解→**当场**提取 S 参数指标(+远场指标),逐点落表 + CSV;单点失败只记该点
3. **扫完默认把参数还原,还原会触发重建、清掉工程里的结果**——结果都在返回表/CSV 里。要细看某点:
   `set_parameters` 落到该值再 `run_solver`
4. 耗时 = 点数 × 单次求解。组合数有 `max_points` 保护(默认 40)。

## 9. 自动优化
两条路,先选对:
- **CST 内置优化器** `run_optimizer(params=[{name,min,max}], goals=[{s:'S1,1', operator:'<', target:-15, fmin, fmax}])`:
  目标是 S 参数 dB(可多个 goal 求和)。**首选**于平滑问题、1-3 个变量、向明确目标精修。
  Trust_Region(默认,起点已接近时最快)/ Nelder_Mead_Simplex / CMAES(全局)。
  实测:单变量 PL、8 次评估以内把谐振从 2.431 推到 2.441GHz,约 2 分钟。
  结束后 CST 把最优值写回参数;工具返回 `params_after` 与当前 S 参数。
- **手动三阶段扫参**(你充当算法):多目标(S11 + 增益 + 轴比…)权衡、想看整个设计空间时。

**开扫/开优化前必做**:显式列出 metric + target + 方向(多目标列清楚等用户确认权衡)。

手动三阶段:
- 阶段 1 粗扫定位:大范围 3-5 点(name `*_coarse`)
- 阶段 2 细扫精修:最优区间附近 5-9 点(name `*_fine`)
- 阶段 3 单点验证:`set_parameters` 落最佳值 → `run_solver` → `get_*` 复核

纪律:每次开扫前估时间(超 5 分钟先告诉用户);阶段 1→2 之间中途汇报;多变量先单变量看敏感性再联合细扫,
别直接 5×5 笛卡尔积;报达标给具体数值("目标 X,实测 Y,偏差 Z");卡住时指出哪个变量到边界,**别无限扩范围撞运气**。

## 10. 指标驱动设计闭环(用户给的是"目标/规格",不是现成尺寸)
1. **检索起手**:`search_designs` → `read_design_card`。**没有匹配卡** → 转 **`cst-search` skill**(检索文献 → 精读提炼 →
   「结构理解表 + 起手尺寸」交用户确认),拿到起手值回第 2 步。
2. **缩放**:闭式公式(优先)或 λ₀ 归一化常数算到目标频率/基板(尺寸 ∝ 1/f;换 εr 必须重算 εeff)→ `set_parameters`。
3. **搭建 + 求解**:§3.5 → §6。
4. **对标门**:从 `get_s_parameters` / `get_farfield_metrics` 取实测,调 **`check_design_targets`**(measured + targets)。
   **这是闭环的客观终止条件,别靠眼估说"差不多达标"。**
5. **不达标 → 定向调**:看 `failed_metrics` + 卡片"起手→调匹配"(通常**频率调辐射体尺寸、匹配调馈电位置**,解耦),
   选控制变量走 §8 / §9,落最佳值后**重跑 `check_design_targets`**,直到 `all_pass` 或说明卡在哪。
6. **收工沉淀**:按 §0.3 录卡(归一化尺寸 + 实测性能 + 出处),按 §0.2 记经验。

要点:**先对标再调、调完再对标**;多目标在 targets 里一次列全,别只盯一个把别的调坏。

## 11. 写原生 VBA(`run_history_vba` / `run_vba_query`)
- `run_history_vba(caption, code)`:进历史树、参数化、Rebuild 会重放——建模用它。失败返回 CST 原文报错,且不会进历史。
- `run_vba_query(code)`:不进历史,查询/后处理用;`Print #fn, …` 输出,数字用 `N(x)` 格式化。
- 写法照 CST 宏录制的历史:`With Brick / .Reset / .Name "x" / .Component "component1" / .Material "PEC" / … / .Create / End With`。
  参数表达式放在字符串里(`.Xrange "-L/2", "L/2"`)。
- ⚠️ **VBA 行尾的 `_` 是续行符**:变量名别以下划线结尾(`ok_`、`r_` 放在行尾会把下一行吞掉,报 "Expecting an expression")。
- 不知道某个对象怎么写:CST 帮助 → VBA 部分,或在 GUI 里手动做一次,再 `list_history(show_code=True)` 看它录下的代码。
