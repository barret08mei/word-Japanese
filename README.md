# 第14课单词测验

《大家的日本语 初级Ⅰ》第2版第14课随机单词测验。Python 管理随机题序和答案判定，React 提供答题界面。

## 直接使用

项目已经生成好前端文件，运行：

```bash
python3 server.py
```

然后打开 <http://127.0.0.1:8000>。

## 修改前端后重新构建

```bash
npm install
npm run build
python3 server.py
```

开发时可分别运行 Python 服务与 Vite：

```bash
python3 server.py
npm run dev
```

## 测试

```bash
python3 -m unittest discover -s tests -v
npm test -- --run
```
