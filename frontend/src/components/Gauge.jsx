import React, { useEffect, useState } from 'react';
import './Gauge.css';

function Gauge({ value, max, unit, label, color = '#00d4ff' }) {
    const [displayValue, setDisplayValue] = useState(0);

    // Smooth animation for value changes
    useEffect(() => {
        const step = (value - displayValue) / 10;
        const interval = setInterval(() => {
            setDisplayValue((prev) => {
                const next = prev + step;
                if (Math.abs(next - value) < Math.abs(step)) {
                    clearInterval(interval);
                    return value;
                }
                return next;
            });
        }, 20);

        return () => clearInterval(interval);
    }, [value]);

    // Calculate gauge rotation (0-270 degrees)
    const percentage = Math.min(displayValue / max, 1);
    const rotation = percentage * 270 - 135; // -135 to 135 degrees

    return (
        <div className="gauge">
            <div className="gauge-label">{label}</div>
            <div className="gauge-container">
                <svg className="gauge-svg" viewBox="0 0 200 200">
                    {/* Background arc */}
                    <path
                        d="M 30 170 A 85 85 0 1 1 170 170"
                        fill="none"
                        stroke="rgba(255, 255, 255, 0.1)"
                        strokeWidth="20"
                        strokeLinecap="round"
                    />

                    {/* Value arc */}
                    <path
                        d="M 30 170 A 85 85 0 1 1 170 170"
                        fill="none"
                        stroke={color}
                        strokeWidth="20"
                        strokeLinecap="round"
                        strokeDasharray={`${percentage * 445} 445`}
                        style={{
                            filter: `drop-shadow(0 0 10px ${color})`,
                            transition: 'stroke-dasharray 0.3s ease-out',
                        }}
                    />

                    {/* Center circle */}
                    <circle
                        cx="100"
                        cy="100"
                        r="60"
                        fill="rgba(0, 0, 0, 0.5)"
                        stroke={color}
                        strokeWidth="2"
                    />

                    {/* Needle */}
                    <line
                        x1="100"
                        y1="100"
                        x2="100"
                        y2="45"
                        stroke={color}
                        strokeWidth="3"
                        strokeLinecap="round"
                        style={{
                            transform: `rotate(${rotation}deg)`,
                            transformOrigin: '100px 100px',
                            transition: 'transform 0.3s ease-out',
                            filter: `drop-shadow(0 0 5px ${color})`,
                        }}
                    />

                    {/* Center dot */}
                    <circle cx="100" cy="100" r="8" fill={color} />
                </svg>

                {/* Value display */}
                <div className="gauge-value">
                    <span className="gauge-number">{Math.round(displayValue)}</span>
                    <span className="gauge-unit">{unit}</span>
                </div>
            </div>

            {/* Min/Max labels */}
            <div className="gauge-labels">
                <span className="gauge-min">0</span>
                <span className="gauge-max">{max}</span>
            </div>
        </div>
    );
}

export default Gauge;
