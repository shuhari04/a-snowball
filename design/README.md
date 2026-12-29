# 建模文件

[零件 STL](../print/STL) 和 [A1 工程](../print/A1-PETG) 是 V1.2 的打印文件。[snow](snow) 保存 11 款成型后的雪球实体，供对照和建模。目录内的九连球包含九个独立球体。

## 生成零件

在当前目录使用 Python 3.14。以下为 macOS / Linux 命令。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python make.py all
python plate.py
```

- 只生成夹臂、转轴、垫片及锁销可运行 `python make.py hardware`。夹臂使用随附的工件标识 [kind-alike.svg](kind-alike.svg)。
- 只生成指定模头可运行 `python make.py paw cube`，再运行 `python plate.py 18-paw 12-cube`。全部名称见 [marks.py](marks.py)。
- `build/STL` 是可打印的零件网格，`build/assembly` 是装配坐标下的辅助模型，包含未切片的几何体和模拟五金件。
- `build/3mf` 是建模用的初始排盘，含 11 个模头、4 种转轴和 2 个替换件工程。夹臂和六件合盘直接使用 [01](../print/A1-PETG/01-arms.3mf) 和[组合盘](../print/combo)。生成结果不覆盖原版。重新生成后，网格三角划分可能有细微差异，打印前请重新切片检查。

## 设计索引

| 文件 | 内容 |
|---|---|
| [接口说明](interface/接口说明.md) | 滑轨毛坯、安装方向与锁孔尺寸 |
| [model.py](model.py) · [logo.py](logo.py) | 夹臂、滑轨、锁销和单侧凹刻 |
| [parts.py](parts.py) | 打印转轴、开口卡扣与螺丝配套件 |
| [skull.py](skull.py) · [molds.py](molds.py) | 骷髅与圆球 |
| [casts.py](casts.py) · [pads.py](pads.py) | 9 款扩展模头与猫爪肉垫细节 |
| [improve.py](improve.py) · [marks.py](marks.py) | 外壳、滑轨支撑片和识别图案 |
| [jobs.py](jobs.py) · [zone.py](zone.py) · [plate.py](plate.py) | 排盘、减重区域与工程导出 |

## 附加工程

- `python combo.py` 从原版 04、12、16 读取六件模型及减重设置，按 [placement.json](placement.json) 的位置生成组合盘，写入 `build/3mf`。
- [repack-mesh.py](repack-mesh.py) 是为两个骷髅工程减面使用的 Blender 脚本。运行时在 `--` 后依次传入输入和输出 3MF 路径。输出路径应与原文件不同。
