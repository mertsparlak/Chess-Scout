"use client";

import { useEffect, useRef } from "react";

export function Knight() {
  const canvas = useRef<HTMLCanvasElement>(null);
  const control = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    const node = canvas.current!;
    const button = control.current!;
    const reduced = matchMedia("(prefers-reduced-motion: reduce)");
    let controller: AbortController;
    function update() {
      controller?.abort();
      node.style.opacity = "0";
      if (reduced.matches || !window.WebGL2RenderingContext) return;
      controller = new AbortController();
      const { signal } = controller;
      void import("./knight-scene")
        .then(({ mountKnight }) => mountKnight(node, signal, button))
        .catch(() => {
          if (!signal.aborted) node.style.opacity = "0";
        });
    }
    update();
    reduced.addEventListener("change", update);
    return () => {
      controller?.abort();
      reduced.removeEventListener("change", update);
    };
  }, []);

  return (
    <button
      ref={control}
      type="button"
      disabled
      title="Dönüşü duraklat"
      className="absolute right-0 top-6 w-[29%] max-w-32 md:max-w-none md:static md:w-full aspect-square disabled:cursor-default bg-[url('/knight.webp')] bg-cover"
    >
      <canvas
        ref={canvas}
        className="block w-full h-full bg-background opacity-0"
      />
    </button>
  );
}
