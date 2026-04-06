import { Mission, Telemetry, Alert, Model } from '../types';

export const MOCK_MODELS: Model[] = [
  { id: '1', name: 'OASIS-V1', version: '1.0.0', latency: 32, mAP: 0.85, iou: 0.82, isDefault: true },
  { id: '2', name: 'OASIS-V2-BETA', version: '2.0.0-beta', latency: 45, mAP: 0.92, iou: 0.88 },
  { id: '3', name: 'OASIS-LITE', version: '1.1.0', latency: 22, mAP: 0.78, iou: 0.75 },
];

export const MOCK_MISSIONS: Mission[] = [
  {
    id: 'M-001',
    vehicleId: 'UGV-Alpha',
    status: 'Active',
    startTime: new Date(Date.now() - 1000 * 60 * 15).toISOString(),
    terrain: 'Rocky field',
    weather: 'Clear',
    light: 'Noon',
  },
  {
    id: 'M-002',
    vehicleId: 'UGV-Bravo',
    status: 'Staging',
    startTime: new Date().toISOString(),
    terrain: 'Open field',
    weather: 'Overcast',
    light: 'Dawn',
  },
  {
    id: 'M-003',
    vehicleId: 'UGV-Gamma',
    status: 'Completed',
    startTime: new Date(Date.now() - 1000 * 60 * 60 * 2).toISOString(),
    endTime: new Date(Date.now() - 1000 * 60 * 60 * 1).toISOString(),
    terrain: 'Mixed',
    weather: 'Clear',
    light: 'Dusk',
    iou: 0.84,
  },
];

export const MOCK_ALERTS: Alert[] = [
  {
    id: 'A-001',
    missionId: 'M-001',
    timestamp: new Date().toISOString(),
    type: 'Rock Detected',
    severity: 'High',
    message: 'Large rock obstacle in vehicle path. 1.5s to deceleration.',
  },
  {
    id: 'A-002',
    missionId: 'M-001',
    timestamp: new Date(Date.now() - 1000 * 60 * 5).toISOString(),
    type: 'Ground Clutter',
    severity: 'Medium',
    message: 'High density ground clutter detected. Reducing speed.',
  },
];

export const generateTelemetry = (missionId: string): Telemetry[] => {
  const telemetry: Telemetry[] = [];
  const now = Date.now();
  for (let i = 0; i < 20; i++) {
    telemetry.push({
      id: `T-${i}`,
      missionId,
      timestamp: new Date(now - (20 - i) * 1000 * 5).toISOString(),
      inferenceSpeed: 35 + Math.random() * 10,
      systemReady: true,
      battery: 85 - i * 0.5,
      signal: 95 - Math.random() * 5,
    });
  }
  return telemetry;
};
