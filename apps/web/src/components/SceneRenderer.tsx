"use client";

/**
 * SceneRenderer — parses WorldLabs scene JSON and renders via R3F.
 *
 * Supports: mesh (box/sphere/cylinder/cone/torus/octahedron),
 *           lights (ambient/point/directional),
 *           animations (float/rotate).
 */

import { useRef } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import {
  OrbitControls,
  Stars,
  GradientTexture,
  Environment,
} from "@react-three/drei";
import * as THREE from "three";
import type { SceneData, SceneEntity } from "@/lib/api";

// ── Animated Wrapper ────────────────────────────────────

function AnimatedMesh({
  entity,
  children,
}: {
  entity: SceneEntity;
  children: React.ReactNode;
}) {
  const ref = useRef<THREE.Group>(null!);

  useFrame(({ clock }) => {
    if (!entity.animation || !ref.current) return;
    const t = clock.getElapsedTime();
    const { type, speed = 1, amplitude = 1, axis = "y" } = entity.animation;

    if (type === "float") {
      ref.current.position.y =
        (entity.position?.[1] ?? 0) + Math.sin(t * speed) * amplitude;
    }
    if (type === "rotate") {
      const a = axis as "x" | "y" | "z";
      ref.current.rotation[a] = t * speed;
    }
  });

  return (
    <group
      ref={ref}
      position={entity.position as [number, number, number]}
      scale={entity.scale as [number, number, number]}
    >
      {children}
    </group>
  );
}

// ── Geometry Factory ────────────────────────────────────

function GeometryComponent({ geometry, args }: { geometry: string; args?: number[] }) {
  switch (geometry) {
    case "box":
      return <boxGeometry args={args as [number, number, number]} />;
    case "sphere":
      return <sphereGeometry args={args as [number, number, number]} />;
    case "cylinder":
      return <cylinderGeometry args={args as [number, number, number, number]} />;
    case "cone":
      return <coneGeometry args={args as [number, number, number]} />;
    case "torus":
      return <torusGeometry args={args as [number, number, number, number]} />;
    case "octahedron":
      return <octahedronGeometry args={args as [number]} />;
    default:
      return <boxGeometry args={[1, 1, 1]} />;
  }
}

// ── Material Factory ────────────────────────────────────

function MaterialComponent({ mat }: { mat: Record<string, unknown> }) {
  return (
    <meshStandardMaterial
      color={(mat.color as string) ?? "#888"}
      roughness={(mat.roughness as number) ?? 0.5}
      metalness={(mat.metalness as number) ?? 0.1}
      emissive={(mat.emissive as string) ?? "#000"}
      emissiveIntensity={(mat.emissiveIntensity as number) ?? 0}
      transparent={(mat.transparent as boolean) ?? false}
      opacity={(mat.opacity as number) ?? 1}
    />
  );
}

// ── Entity Renderer ─────────────────────────────────────

function EntityRenderer({ entity }: { entity: SceneEntity }) {
  if (entity.type === "light") {
    const color = entity.color ?? "#fff";
    const intensity = entity.intensity ?? 1;
    const pos = entity.position as [number, number, number] | undefined;

    switch (entity.lightType) {
      case "ambient":
        return <ambientLight color={color} intensity={intensity} />;
      case "directional":
        return (
          <directionalLight
            color={color}
            intensity={intensity}
            position={pos ?? [5, 10, 5]}
          />
        );
      case "point":
      default:
        return (
          <pointLight
            color={color}
            intensity={intensity}
            position={pos ?? [0, 5, 0]}
            distance={50}
          />
        );
    }
  }

  if (entity.type === "mesh" && entity.geometry) {
    return (
      <AnimatedMesh entity={entity}>
        <mesh>
          <GeometryComponent geometry={entity.geometry} args={entity.args} />
          <MaterialComponent mat={(entity.material as Record<string, unknown>) ?? {}} />
        </mesh>
      </AnimatedMesh>
    );
  }

  // gltf_asset placeholder — in production, use useGLTF
  if (entity.type === "gltf_asset") {
    return (
      <AnimatedMesh entity={entity}>
        <mesh>
          <sphereGeometry args={[0.5, 16, 16]} />
          <meshStandardMaterial color="#ff0" wireframe />
        </mesh>
      </AnimatedMesh>
    );
  }

  return null;
}

// ── Sky Gradient ────────────────────────────────────────

function SkyGradient({ args }: { args: string[] }) {
  return (
    <mesh scale={[100, 100, 100]}>
      <sphereGeometry args={[1, 32, 32]} />
      <meshBasicMaterial side={THREE.BackSide}>
        <GradientTexture stops={args.map((_, i) => i / (args.length - 1))} colors={args} />
      </meshBasicMaterial>
    </mesh>
  );
}

// ── Main Canvas Component ───────────────────────────────

export default function SceneRenderer({ scene }: { scene: SceneData }) {
  const cam = scene.scene.camera;
  const env = scene.scene.environment;

  return (
    <Canvas
      camera={{
        position: cam.position as [number, number, number],
        fov: cam.fov,
      }}
      style={{ width: "100%", height: "100%" }}
      gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping }}
    >
      {/* Sky */}
      {env.sky && <SkyGradient args={env.sky.args} />}

      {/* Fog */}
      {env.fog && (
        <fog attach="fog" args={[env.fog.color, env.fog.near, env.fog.far]} />
      )}

      {/* Default lights if none in entities */}
      <ambientLight intensity={0.3} />

      {/* Stars background */}
      <Stars radius={80} depth={50} count={3000} factor={4} saturation={0.5} />

      {/* Entities */}
      {scene.entities.map((entity) => (
        <EntityRenderer key={entity.name} entity={entity} />
      ))}

      <OrbitControls
        enableDamping
        dampingFactor={0.05}
        minDistance={3}
        maxDistance={50}
      />
    </Canvas>
  );
}
