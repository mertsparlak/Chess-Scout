"use client";

import {
  motion,
  useInView,
  useMotionValue,
  useReducedMotion,
  useSpring,
} from "motion/react";
import { useEffect, useRef } from "react";
import { number } from "@/lib/report";

// React Bits BlurText, reduced to a single word stagger for newly loaded profiles.
export function BlurText({ text }: { text: string }) {
  const reduced = useReducedMotion();
  if (reduced) return text;
  return (
    <>
      <span className="sr-only">{text}</span>
      {text.split(" ").map((word, i) => (
        <motion.span
          key={i}
          aria-hidden
          className="inline-block max-w-full"
          initial={{ opacity: 0, y: 5, filter: "blur(3px)" }}
          animate={{ opacity: 1, y: 0, filter: "blur(0px)" }}
          transition={{ duration: 0.24, delay: i * 0.035 }}
        >
          {word}&nbsp;
        </motion.span>
      ))}
    </>
  );
}

// Magic UI NumberTicker. Keep the final number stable for assistive tech and print.
export function NumberTicker({ value }: { value: number }) {
  const ref = useRef<HTMLSpanElement>(null);
  const active = useInView(ref, { once: true });
  const reduced = useReducedMotion();
  const target = useMotionValue(0);
  const spring = useSpring(target, { damping: 36, stiffness: 360 });
  useEffect(() => {
    if (reduced || !active) return;
    const formatter = new Intl.NumberFormat("tr-TR", {
      maximumFractionDigits: 1,
    });
    const stop = spring.on("change", (v) => {
      if (ref.current) ref.current.textContent = formatter.format(v);
    });
    const finish = spring.on("animationComplete", () => {
      if (ref.current) ref.current.textContent = number(value);
    });
    target.set(value);
    return () => {
      stop();
      finish();
    };
  }, [active, reduced, spring, target, value]);
  if (reduced) return number(value);
  return (
    <>
      <span className="sr-only print:not-sr-only">{number(value)}</span>
      <span aria-hidden className="print:hidden" ref={ref}>
        0
      </span>
    </>
  );
}
