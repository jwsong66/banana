# 拉取并导出 Neo4j 镜像说明

目的：当本机无法直接从 Docker Hub 拉取镜像时，可以在能访问 Docker Hub 的机器上拉取镜像并导出为 tar 文件，然后把文件拷贝到本机并导入。

步骤（在有外网的 Linux/macOS 机器上）：

1. 进入仓库 `scripts` 目录并运行：

```bash
bash pull-and-save-neo4j.sh
```

2. 将生成的 `neo4j_5.14.tar` 通过 `scp`、`rsync` 或移动存储拷贝到目标（此机器）。

示例：

```bash
# 在远程机器上
scp neo4j_5.14.tar user@yourhost:/path/to/target/

# 在本机上（接收后）
# 将文件放到仓库根或任意目录，然后运行：
docker load -i neo4j_5.14.tar
docker images | grep neo4j

# 启动服务
docker-compose up -d
```

步骤（在 Windows 可访问 Docker Hub 的机器上，使用 PowerShell）：

```powershell
# 在远程 Windows 机器上
.\pull-and-save-neo4j.ps1
# 将 neo4j_5.14.tar 传回来（SCP/文件共享/USB）

# 在本机（接收后）
docker load -i neo4j_5.14.tar
docker images -a | Select-String neo4j

docker-compose up -d
```

注意：如果 `docker-compose up` 使用的镜像标签与 `neo4j:5.14` 不同，请修改 `docker-compose.yml` 中 `image` 字段或在本机给要用的标签打上本地 tag：

```bash
# 示例：把本地镜像 re-tag 为自定义仓库名
docker tag neo4j:5.14 registry.example.com/your-repo/neo4j:5.14
```
