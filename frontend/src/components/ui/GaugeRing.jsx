import React from "react";

export function GaugeRing({ percentage, label, color, size = 136 }) {
  const radius = size * 0.37;
  const center = size / 2;
  const circumference = 2 * Math.PI * radius;
  const filled = (Math.min(Math.max(percentage, 0), 100) / 100) * circumference;

  return (
    <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`}>
      <circle
        cx={center}
        cy={center}
        r={radius}
        fill="none"
        stroke="var(--border-strong)"
        strokeWidth="14"
      />
      <circle
        cx={center}
        cy={center}
        r={radius}
        fill="none"
        stroke={color}
        strokeWidth="14"
        strokeDasharray={`${filled} ${circumference}`}
        strokeLinecap="round"
        transform={`rotate(-90 ${center} ${center})`}
      />
      <text
        x={center}
        y={center - 3}
        textAnchor="middle"
        fontSize="18"
        fontWeight="800"
        fill={color}
      >
        {percentage}%
      </text>
      <text x={center} y={center + 15} textAnchor="middle" fontSize="10.5" fill="var(--muted)">
        {label}
      </text>
    </svg>
  );
}
