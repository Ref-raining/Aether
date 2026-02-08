/**
 * Shared TypeScript types for Aether Archipelago.
 * Can be imported by both frontend and backend.
 */

export type GenerationStatus = "PENDING" | "PROCESSING" | "COMPLETED" | "FAILED";

export interface SceneData {
  scene: {
    camera: {
      position: [number, number, number];
      fov: number;
    };
    environment: {
      sky?: { type: string; args: string[] };
      fog?: { color: string; near: number; far: number };
      physics: { gravity: [number, number, number] };
    };
  };
  entities: SceneEntity[];
  metadata?: Record<string, unknown>;
}

export interface SceneEntity {
  name: string;
  type: "mesh" | "gltf_asset" | "light";
  geometry?: string;
  args?: number[];
  url?: string;
  position?: [number, number, number];
  scale?: [number, number, number];
  material?: {
    color?: string;
    roughness?: number;
    metalness?: number;
    emissive?: string;
    emissiveIntensity?: number;
    transparent?: boolean;
    opacity?: number;
  };
  animation?: {
    type: "float" | "rotate" | "flow";
    axis?: "x" | "y" | "z";
    speed?: number;
    amplitude?: number;
  };
  physics?: "fixed" | "dynamic" | "kinematic";
  lightType?: "ambient" | "directional" | "point" | "spot";
  color?: string;
  intensity?: number;
}
