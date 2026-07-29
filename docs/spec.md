# Spec: 第14课单词随机测验

## Objective

为《大家的日本语 初级Ⅰ》第2版第14课制作一个中文释义测验。学习者看到随机日语词，可点击喇叭播放日语发音，输入中文意思并提交；系统即时显示正误与参考答案，一轮内不重复，结束后显示正确数、总数和正确率。

## Tech Stack

- Python 3 标准库 HTTP 服务：提供随机题序、答案判定和静态文件服务
- React 18 + Vite：单页交互界面
- Python `unittest`：后端业务与 API 测试
- Vitest：前端状态逻辑测试

## Commands

- 安装前端依赖：`npm install`
- 开发前端：`npm run dev`
- 启动完整应用：`npm run build && python3 server.py`
- 后端测试：`python3 -m unittest discover -s tests -v`
- 前端测试：`npm test -- --run`
- 生产构建：`npm run build`

## Project Structure

- `server.py`：Python API 与生产静态文件服务
- `vocabulary.py`：第14课词表和答案规范化
- `src/`：React 页面、样式和前端测验状态
- `tests/`：Python 单元及 API 测试
- `docs/`：项目规格

## Code Style

Python 使用小写下划线命名和显式数据结构；React 使用函数组件、局部状态和语义化 HTML。

```python
def normalize_answer(value: str) -> str:
    return "".join(value.strip().lower().split())
```

## Testing Strategy

- 单元测试验证词条唯一、随机题序无重复、中文同义词及整轮统计。
- API 测试验证创建轮次、提交答案、非法请求和最终结果。
- 前端测试验证进度与正确率计算；生产构建验证组件可编译。

## Boundaries

- Always：API 边界校验输入；不向未作答页面泄露答案；正误除颜色外同时显示文字与符号。
- Ask first：增加账户、持久化数据库或联网功能。
- Never：记录用户输入到外部服务；在同一轮重复出题。

## Success Criteria

- 一轮覆盖第2版第14课全部收录词条，顺序随机且无重复。
- 空答案不能提交；回车可确认答案。
- 输入框右上方提供有可访问名称的发音按钮，朗读假名且不朗读动词类别或占位符号。
- 正确反馈为绿色且显示“回答正确”，错误反馈为红色且显示“回答错误”。
- 每题显示参考中文答案；整轮结束显示正确数、总数、正确率并可重新开始。
- 320px 到桌面宽度均可使用，键盘焦点和动态反馈可被辅助技术识别。

## Open Questions

无。默认接受词表中配置的常见中文同义词，不做模糊语义推断。
