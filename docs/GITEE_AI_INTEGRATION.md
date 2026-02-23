# Gitee AI Qwen-Image-Edit-2511 集成说明

## 概述

本项目现已支持使用 Gitee AI 的 Qwen-Image-Edit-2511 模型进行 sprite sheet 生成。
该模型通过异步 API 工作，可以直接生成完整的 4x4 网格 sprite sheet。

## 配置

### 环境变量

在 `.env` 文件中添加以下配置：

```bash
# Gitee AI API Configuration
SPRITE_GITEE_AI_API_KEY=your_gitee_ai_api_key
SPRITE_GITEE_AI_IMAGE_API_URL=https://ai.gitee.com/v1/async/images/edits
SPRITE_GITEE_AI_TASK_API_URL=https://ai.gitee.com/api/v1/task
SPRITE_GITEE_AI_IMAGE_MODEL=Qwen-Image-Edit-2511

# 轮询配置（可选）
SPRITE_GITEE_AI_POLL_INTERVAL=2.0        # 状态轮询间隔（秒）
SPRITE_GITEE_AI_MAX_POLL_TIME=300.0      # 最大等待时间（秒）

# 生成参数（可选）
SPRITE_GITEE_AI_DEFAULT_STEPS=50         # 推理步数
SPRITE_GITEE_AI_DEFAULT_GUIDANCE=1.0     # 引导系数
```

### 启用 Gitee AI

将 `SPRITE_IMAGE_MODEL` 设置为 `Qwen-Image-Edit-2511`：

```bash
SPRITE_IMAGE_MODEL=Qwen-Image-Edit-2511
```

或者直接使用默认配置（默认已配置为 Gitee AI）。

## 工作流程

1. **提交任务**: 后端向 Gitee AI API 提交图像生成任务
2. **轮询状态**: 后端定期轮询任务状态（每 2 秒）
3. **下载结果**: 任务完成后，下载生成的 sprite sheet
4. **后处理**: 根据需要进行背景去除处理
5. **生成代码**: 生成相应的代码文件（JSON、Go、C++ 等）

## API 流程

### 1. 提交任务

```
POST https://ai.gitee.com/v1/async/images/edits
Content-Type: multipart/form-data

- model: "Qwen-Image-Edit-2511"
- prompt: "Pixel art, sprite sheet, 4x4 grid walking animation: ..."
- num_inference_steps: "50"
- guidance_scale: "1"
- image: (optional) reference image
```

响应：
```json
{
    "task_id": "5PWSPREQLWRABDKQCVRXB0TPNSRCFIR2",
    "status": "waiting",
    "urls": {
        "get": "https://ai.gitee.com/api/v1/task/5PWSPREQLWRABDKQCVRXB0TPNSRCFIR2",
        "cancel": "..."
    }
}
```

### 2. 查询状态

```
GET https://ai.gitee.com/api/v1/task/{task_id}
```

响应：
```json
{
    "task_id": "...",
    "status": "success",
    "output": {
        "file_url": "https://..."
    }
}
```

## Prompt 格式

Gitee AI 使用以下格式的 prompt：

```
{style}, sprite sheet, 4x4 grid {animation_type}: {description}, transparent background
```

示例：
- `Pixel art, sprite sheet, 4x4 grid walking animation: A knight in shining armor, transparent background`
- `Cartoon style, sprite sheet, 4x4 grid animation: A magical wizard casting a spell, transparent background`

## 前端兼容性

前端无需修改，现有的轮询机制（每 2 秒检查状态）与 Gitee AI 的异步 API 完全兼容。

## 注意事项

1. **超时处理**: 默认最大等待时间为 300 秒（5 分钟），可根据需要调整
2. **背景去除**: Gitee AI 生成的图像可能需要后处理去除背景
3. **Sprite 布局**: Gitee AI 固定生成 4x4 网格（16 帧）的 sprite sheet
4. **API 密钥**: 确保在 `.env` 文件中配置有效的 Gitee AI API 密钥

## 测试

运行测试脚本：

```bash
cd backend
python test_gitee_client.py
```

## 故障排除

### 任务超时

如果任务经常超时，可以增加最大等待时间：
```bash
SPRITE_GITEE_AI_MAX_POLL_TIME=600.0
```

### API 密钥错误

确保 API 密钥有效且有足够的配额。

### 生成质量不佳

调整生成参数：
```bash
SPRITE_GITEE_AI_DEFAULT_STEPS=80      # 增加推理步数
SPRITE_GITEE_AI_DEFAULT_GUIDANCE=1.5  # 调整引导系数
```
