// 枚举类型
export type Style = 'pixel-art' | 'realistic' | 'cartoon' | 'isometric'
export type RequestStatus = 'processing' | 'generating' | 'processing_images' | 'completed' | 'failed'
export type AssetStatus = 'processing' | 'completed' | 'failed'
export type QualityLevel = 'excellent' | 'good' | 'acceptable' | 'poor'

// 请求模型
export interface SpriteSize {
  width: number
  height: number
}

export interface AnimationConfig {
  frames: number
  duration: number
  looping: boolean
}

export interface QualityCheckConfig {
  check_frame_consistency: boolean
  check_alpha_quality: boolean
  check_color_consistency: boolean
}

export interface GenerationRequest {
  prompt: string
  sprite_count: number
  sprite_size: SpriteSize
  style: Style
  background_color: string
  animation?: AnimationConfig
  quality_check?: QualityCheckConfig
  use_seed: boolean
  seed?: number
  use_image_to_image: boolean
  image_to_image_strength?: number
}

export interface AssetCreate {
  name: string
  prompt: string
  sprite_count: number
  sprite_size: number
  sprite_height: number
  style: string
  background_color: string
  use_seed: boolean
  seed?: number
  use_image_to_image: boolean
  image_to_image_strength?: number
}

export interface ProjectCreate {
  name: string
  description?: string
}

export interface ProjectUpdate {
  name?: string
  description?: string
}

// 响应模型
export interface GenerationResponse {
  request_id: string
  status: RequestStatus
  estimated_completion?: string
  created_at: string
}

export interface SpriteMetadata {
  format: string
  width: number
  height: number
  sprite_count: number
}

export interface QualityMetrics {
  frame_consistency?: {
    ssim_score: number
    psnr_score: number
    passed: boolean
  }
  alpha_quality?: {
    edge_quality: number
    has_halo_artifacts: boolean
    passed: boolean
  }
  color_consistency?: {
    histogram_similarity: number
    brightness_consistency: number
    passed: boolean
  }
  overall_quality: QualityLevel
  passed: boolean
  issues: string[]
}

export interface GenerationResult {
  sprite_sheet_url: string
  metadata: SpriteMetadata
  quality_metrics?: QualityMetrics
}

export interface RequestStatusResponse {
  request_id: string
  status: RequestStatus
  created_at: string
  completed_at?: string
  result?: GenerationResult
  error?: string
}

export interface Project {
  id: string
  name: string
  description?: string
  created_at: string
  updated_at: string
}

export interface ProjectSummary {
  id: string
  name: string
  description?: string
  asset_count: number
  created_at: string
}

export interface Asset {
  id: string
  project_id: string
  name: string
  prompt: string
  status: AssetStatus
  sprite_sheet_url?: string
  metadata?: SpriteMetadata
  quality_metrics?: QualityMetrics
  error?: string
  created_at: string
  updated_at: string
}

export interface AssetSummary {
  id: string
  project_id: string
  name: string
  status: AssetStatus
  prompt_summary: string
  created_at: string
}

// 健康检查
export interface HealthResponse {
  status: string
  version: string
  dependencies: {
    qianwen_api: string
    storage: string
  }
}
