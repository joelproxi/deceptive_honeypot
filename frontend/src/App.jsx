import React, { useState, useEffect } from 'react';
import './App.css';
import Gauge from './components/Gauge';
import ThreatHistory from './components/ThreatHistory';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const POLL_INTERVAL = 100; // 100ms

function App() {
    const [telemetry, setTelemetry] = useState(null);
    const [isHacked, setIsHacked] = useState(false);
    const [lastThreatCount, setLastThreatCount] = useState(0);
    const [isAttacking, setIsAttacking] = useState(false);
    const [shake, setShake] = useState(false);

    const [responseTime, setResponseTime] = useState(null);

    // Poll telemetry every 100ms
    useEffect(() => {
        const fetchTelemetry = async () => {
            try {
                const response = await fetch(`${API_URL}/telemetry`);
                const data = await response.json();
                setTelemetry(data);

                // Use mode from backend
                if (data.mode === 'HONEYPOT') {
                    setIsHacked(true);
                    if (!isHacked) { // Trigger effect only on transition
                        setShake(true);
                        setTimeout(() => setShake(false), 500);
                    }
                } else {
                    setIsHacked(false);
                }
            } catch (error) {
                console.error('Error fetching telemetry:', error);
            }
        };

        const interval = setInterval(fetchTelemetry, POLL_INTERVAL);
        return () => clearInterval(interval);
    }, [isHacked]); // Simplified dependency array

    // Simulate brake attack
    const simulateAttack = async () => {
        setIsAttacking(true);
        const start = performance.now();
        try {
            const response = await fetch(`${API_URL}/can/inject`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    can_id: '0x01',
                    data: 'FF',
                }),
            });

            const result = await response.json();
            const elapsed = performance.now() - start;
            setResponseTime(elapsed.toFixed(2));
            console.log(`Attack simulated. Latency: ${elapsed.toFixed(2)}ms`, result);
        } catch (error) {
            console.error('Error simulating attack:', error);
        } finally {
            setTimeout(() => setIsAttacking(false), 1000);
        }
    };

    const currentState = telemetry?.current_state || {};
    const speed = currentState.speed || 0;
    const rpm = currentState.rpm || 0;
    const threatHistory = telemetry?.threat_history || [];

    return (
        <div className={`app ${isHacked ? 'hacked' : ''} ${shake ? 'shake' : ''}`}>
            <div className="container">
                {/* Header */}
                <header className="header">
                    <h1>🚗 Deceptive Digital Twin</h1>
                    <p className="subtitle">Vehicle Cybersecurity Honeypot Dashboard</p>
                </header>

                {/* Status Indicator */}
                <div className={`status-indicator ${isHacked ? 'status-hacked' : 'status-nominal'}`}>
                    <div className="status-icon">
                        {isHacked ? '⚠️' : '✅'}
                    </div>
                    <div className="status-text">
                        <div className="status-label">System Status</div>
                        <div className="status-value">
                            {isHacked ? 'HACKED' : 'NOMINAL'}
                        </div>
                    </div>
                </div>

                {/* Gauges */}
                <div className="gauges-container">
                    <Gauge
                        value={speed}
                        max={200}
                        unit="km/h"
                        label="Speed"
                        color={isHacked ? '#ff3b3b' : '#00d4ff'}
                    />
                    <Gauge
                        value={rpm}
                        max={7000}
                        unit="RPM"
                        label="Engine RPM"
                        color={isHacked ? '#ff3b3b' : '#00ff88'}
                    />
                </div>

                {/* Vehicle State Details */}
                <div className="state-details">
                    <div className="state-card">
                        <div className="state-label">Target Speed</div>
                        <div className="state-value">{currentState.target_speed?.toFixed(1) || '0.0'} km/h</div>
                    </div>
                    <div className="state-card">
                        <div className="state-label">Throttle</div>
                        <div className="state-value">{((currentState.throttle || 0) * 100).toFixed(0)}%</div>
                    </div>
                    <div className="state-card">
                        <div className="state-label">Brake Status</div>
                        <div className="state-value">{currentState.brake_applied ? '🔴 Applied' : '🟢 Released'}</div>
                    </div>
                    <div className="state-card">
                        <div className="state-label">Gear</div>
                        <div className="state-value">{currentState.gear || 'N'}</div>
                    </div>
                </div>

                {/* Attack Simulation Button */}
                <div className="attack-section">
                    <button
                        className={`attack-button ${isAttacking ? 'attacking' : ''}`}
                        onClick={simulateAttack}
                        disabled={isAttacking}
                    >
                        {isAttacking ? '🔥 ATTACKING...' : '💣 SIMULATE BRAKE ATTACK'}
                    </button>
                    <p className="attack-description">
                        Simulates a malicious CAN bus injection (Brake Disable: 0x01 = 0xFF)
                    </p>
                    {responseTime && (
                        <div className="latency-metric" style={{ marginTop: '10px', color: responseTime < 10 ? '#00ff88' : '#ff3b3b', fontWeight: 'bold' }}>
                            ⚡ API Latency: {responseTime}ms {responseTime < 10 && " (REAL-TIME)"}
                        </div>
                    )}
                </div>

                {/* Threat History */}
                <ThreatHistory threats={threatHistory} />

                {/* Connection Status */}
                <div className="connection-status">
                    <div className={`connection-dot ${telemetry ? 'connected' : 'disconnected'}`}></div>
                    <span>Backend: {telemetry ? 'Connected' : 'Disconnected'}</span>
                </div>
            </div>
        </div>
    );
}

export default App;
