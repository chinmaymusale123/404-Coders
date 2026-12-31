export interface ScaleScores {
  '1'?: number
  '2'?: number
  '4'?: number
  [key: string]: number | undefined
}

export interface NeighbourMatch {
  rank: number
  mars_region: string
  latitude: number
  longitude: number
  distance: number
  similarity_percentile: number
}

export interface CandidateResult {
  candidate_id: string
  earth_region: string
  latitude: number
  longitude: number
  aggregate_similarity_percentile: number
  scale_scores: ScaleScores
  mars_matches: NeighbourMatch[]
  provenance: {
    model_version: string
    dataset_snapshot: string
    run_id: string
  }
}

export interface AnalysisRun {
  run_id: string
  status: 'processing' | 'complete' | 'error'
  created_at: string
  completed_at: string | null
  scales: number[]
  k: number
  model_version: string
  dataset_snapshot: string
  error_message: string | null
  earth_region: string | null
}

export interface AnalysisRunRequest {
  scales?: number[]
  k?: number
  model_version?: string
  earth_region?: string
}

export interface ModelVersion {
  model_id: string
  name: string
  version: string
  status: 'active' | 'experimental' | 'planned'
  description: string
  features: string[]
  created_at: string
}

export interface Dataset {
  dataset_id: string
  planet: 'Earth' | 'Mars'
  instrument: string
  resolution_m: number
  crs: string
  coverage: string
  version: string
  licence: string
}

export interface HealthStatus {
  status: string
  version: string
  model: string
  model_version: string
}

export interface GeophysicalSource {
  source_id: string
  planet: 'Earth' | 'Mars'
  modality: 'magnetic' | 'electric'
  dataset: string
  instrument: string
  data_product: string
  measured_parameters: string[]
  units: string[]
  archive_url: string
  data_status: 'archive_available' | 'sample_loaded'
  comparison_note: string
}

export interface GeophysicalMeasurement {
  measurement_id: string
  source_id: string
  planet: 'Earth' | 'Mars'
  modality: 'magnetic' | 'electric'
  measurement: string
  measurement_basis: 'direct_measurement' | 'derived_attribute'
  source_parameters: string[]
  derivation: string
  units: string
  data_product: string
  product_file: string
  product_url: string
  interval_start: string
  interval_end: string
  coordinate_frame: string | null
  aggregation: string
  quality_filter: string
  sample_count: number
  summary: {
    mean: number
    median: number
    minimum: number
    maximum: number
    sample_count: number
  }
  hourly_averages: Array<{
    hour_utc: string
    value: number
    sample_count: number
  }>
  checksum_algorithm: 'MD5' | 'SHA-256'
  checksum_origin: 'PDS label' | 'computed locally'
  source_checksum: string
  interpretation_note: string
}
