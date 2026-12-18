export type RiskLevel = 0 | 1 | 2 | 3 | 4;

export interface Checkpoint {
  mile: number;
  lat: number;
  lon: number;
  eta: string;
  windMph: number;
  rainInHr: number;
  snowInHr: number;
  level: RiskLevel;
  reasons: string[];
}

export interface RouteSummary {
  milesByLevel: Record<"Low" | "Moderate" | "High" | "Severe" | "NoTravel", number>;
  averageRisk: number;
  worstLevel: RiskLevel;
}

export interface RouteOption {
  id: string;
  distanceMiles: number;
  durationMinutes: number;
  geometry: GeoJSON.LineString;
  checkpoints: Checkpoint[];
  summary: RouteSummary;
  rank: number;
  rankReason?: string;
}

export interface HeatmapCell {
  index: number;
  levels: number[];
}

export interface Heatmap {
  bounds: [number, number, number, number] | null;
  cols: number;
  rows: number;
  startTime: string;
  cells: HeatmapCell[];
}

export interface PlanResponse {
  resolvedOrigin: { lat: number; lon: number; label: string };
  resolvedDestination: { lat: number; lon: number; label: string };
  routes: RouteOption[];
  recommendation: { routeId: string; safe: boolean; reason: string };
  heatmap: Heatmap;
  warnings: string[];
}

export interface PlanRequest {
  origin: string;
  destination: string;
  departureTime: string;
  loadWeightLb: number;
  intervalMiles: 10 | 25 | 50;
}
