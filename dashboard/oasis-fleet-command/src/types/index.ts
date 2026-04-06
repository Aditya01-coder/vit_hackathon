export type MissionStatus = 'Staging' | 'Active' | 'Completed' | 'Aborted';
export type TerrainType = 'Open field' | 'Dense ground clutter' | 'Rocky field' | 'Mixed';
export type WeatherType = 'Clear' | 'Overcast' | 'Sandstorm';
export type LightLevel = 'Dawn' | 'Noon' | 'Dusk';
export type AlertType = 'Rock Detected' | 'Log Detected' | 'Ground Clutter';
export type AlertSeverity = 'Low' | 'Medium' | 'High';

export interface Mission {
  id: string;
  vehicleId: string;
  status: MissionStatus;
  startTime: string;
  endTime?: string;
  terrain: TerrainType;
  weather: WeatherType;
  light: LightLevel;
  iou?: number;
}

export interface Telemetry {
  id: string;
  missionId: string;
  timestamp: string;
  inferenceSpeed: number;
  systemReady: boolean;
  battery: number;
  signal: number;
}

export interface Alert {
  id: string;
  missionId: string;
  timestamp: string;
  type: AlertType;
  severity: AlertSeverity;
  message: string;
}

export interface Model {
  id: string;
  name: string;
  version: string;
  latency: number;
  mAP: number;
  iou: number;
  isDefault?: boolean;
}
