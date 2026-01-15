import React from 'react';
import './ThreatHistory.css';

function ThreatHistory({ threats }) {
    if (!threats || threats.length === 0) {
        return (
            <div className="threat-history">
                <h2 className="threat-title">🛡️ Threat History</h2>
                <div className="no-threats">
                    <p>No threats detected yet</p>
                    <p className="no-threats-subtitle">System operating normally</p>
                </div>
            </div>
        );
    }

    return (
        <div className="threat-history">
            <h2 className="threat-title">🛡️ Threat History</h2>
            <div className="threat-list">
                {threats.slice().reverse().map((threat, index) => (
                    <div
                        key={index}
                        className={`threat-item threat-${threat.threat_level}`}
                    >
                        <div className="threat-header">
                            <span className="threat-badge">{threat.threat_level.toUpperCase()}</span>
                            <span className="threat-score">Score: {threat.threat_score}</span>
                            <span className="threat-time">
                                {new Date(threat.timestamp).toLocaleTimeString()}
                            </span>
                        </div>
                        <div className="threat-body">
                            <div className="threat-system">
                                <strong>System:</strong> {threat.system}
                            </div>
                            <div className="threat-can">
                                <strong>CAN:</strong> {threat.can_id} = {threat.data}
                            </div>
                            <div className="threat-reason">{threat.reason}</div>
                            {threat.ai_narrative && (
                                <div className="threat-ai-narrative">
                                    <strong>🤖 AI Response:</strong> {threat.ai_narrative}
                                </div>
                            )}
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
}

export default ThreatHistory;
