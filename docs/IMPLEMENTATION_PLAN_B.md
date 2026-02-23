# 方案 B 实现总结：必须在 Project 内生成素材

## 实现概述

修改了 Sprite 生成流程，用户现在必须：
1. 先创建或选择一个 Project
2. 从 Project 进入生成页面 (`/projects/:projectId/create`)
3. 生成完成后自动保存到该项目

## 改动文件

### 路由配置
**文件**: `frontend/src/router/index.ts`

修改：
- `/create` → `/projects/:projectId/create`
- 新增路由参数 `projectId`，必须先选择项目

### 生成器视图
**文件**: `frontend/src/views/GeneratorView.vue`

新增功能：
- 从路由获取 `projectId` 参数
- 页面加载时自动获取项目信息
- 生成完成后自动调用 `saveToProject()` 保存到项目
- 显示项目信息横幅（Project banner）
- 显示保存状态（Saving... / Saved!）
- 新增"Back to Project"按钮
- 生成完成后跳转到资产详情页

关键代码变更：
```typescript
const projectId = computed(() => route.params.projectId as string)
const currentProject = ref<any>(null)
const savedAssetId = ref<string | null>(null)

// 自动生成后保存到项目
async function saveToProject(requestId: string) {
  const result = generatorStore.currentRequest.result
  const assetData: AssetCreate = { ... }
  const asset = await assetsStore.create(projectId.value, assetData)
  savedAssetId.value = asset.id
}
```

### 项目视图
**文件**: `frontend/src/views/ProjectsView.vue`

新增：
- 每个项目卡片增加 "+ SPRITE" 按钮
- 点击直接进入该项目的生成页面

```typescript
function createSprite(id: string, event: Event) {
  event.stopPropagation()
  router.push(`/projects/${id}/create`)
}
```

### 导航更新

**文件**: `frontend/src/components/layout/PixelHeader.vue`
- 移除 "Create" 导航项（现在需要从 Projects 进入）

**文件**: `frontend/src/components/layout/PixelSidebar.vue`
- 移除 "Create" 菜单项

**文件**: `frontend/src/views/HomeView.vue`
- `goToCreate()` 改为跳转到 `/projects`

**文件**: `frontend/src/views/LandingView.vue`
- `goToCreate()` 改为跳转到 `/projects`

## 用户流程

### 新用户体验
```
1. 访问 Dashboard
   ↓
2. 点击 "+ New Sprite" 或 "+ New Project"
   ↓
3. 创建项目（如果还没有项目）
   ↓
4. 进入项目详情页 或 直接在项目列表点击 "+ SPRITE"
   ↓
5. 进入生成页面（顶部显示所属项目）
   ↓
6. 配置 sprite 参数并点击 "GENERATE SPRITE"
   ↓
7. 等待生成完成 → 自动保存到项目
   ↓
8. 点击 "View Asset" 查看详情 或 "Back to Project" 返回
```

### 已有项目用户体验
```
1. 访问 Projects 页面
   ↓
2. 点击任意项目的 "+ SPRITE" 按钮
   ↓
3. 直接进入生成页面
   ↓
4. 生成并自动保存
```

## UI 状态

### 生成页面顶部项目信息横幅
```
Project: [项目名称] | [Will save here ✓]
```

### 保存状态显示
1. **Saving...**: 生成完成后显示 "Saving to project..."
2. **Saved!**: 保存成功后显示 "Saved to Project! Asset has been added to your project"

### 按钮状态
- 生成前："GENERATE SPRITE"
- 生成中："CANCEL"
- 保存中：禁用状态
- 保存完成："View Asset" / "Generate Another"

## 样式新增

### 项目横幅样式
```css
.project-banner {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  background: var(--pixel-bg-medium);
  border: 2px solid var(--pixel-border);
  margin-bottom: 24px;
}

.project-banner--loading { color: var(--pixel-text-muted); }
.project-banner__name { font-weight: bold; }
```

### 保存状态样式
```css
.status-saving { /* 保存中 */ }
.status-saved { /* 保存成功 */ }
.saving-text { color: var(--pixel-primary); }
.success-text { color: var(--pixel-secondary); }
```

### 项目卡片操作按钮
```css
.project-card__actions {
  display: flex;
  gap: 8px;
}
```

## API 调用流程

```
1. generatorStore.generate()
   → POST /v1/generate
   ← { request_id, status: "processing" }

2. 轮询状态 (每 2 秒)
   → GET /v1/requests/{id}
   ← { status: "completed", result: {...} }

3. 保存到项目
   → POST /v1/projects/{projectId}/assets
   ← { id, project_id, status: "processing" }
```

## 优点

1. **更好的组织**: 所有素材都属于某个项目，不会孤立存在
2. **清晰的上下文**: 用户知道生成的是什么项目的素材
3. **简化流程**: 不需要额外选择保存位置
4. **数据一致性**: 每个 asset 都有 project_id 关联

## 注意事项

1. 用户必须先创建项目才能生成素材
2. 如果没有项目，访问 `/projects` 会显示空状态引导创建
3. 生成页面无法直接访问（必须有 projectId 参数）
4. 如果项目不存在，会自动重定向到项目列表

## 后续优化建议

1. 在项目详情页增加更明显的 "Generate Sprite" 按钮
2. 保存成功后显示项目名称和查看详情链接
3. 支持批量生成多个 sprite 到同一项目
4. 保存时允许自定义 asset 名称（现在使用默认名称）
