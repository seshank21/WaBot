'use client';

import React from 'react';
import { Handle, Position, NodeProps } from 'reactflow';

interface Condition {
    id: string;
    variable: string;
    operator: 'equals' | 'contains' | 'startsWith' | 'endsWith' | 'gt' | 'lt' | 'regex';
    value: string;
    targetNodeId: string | null;
}

interface ConditionData {
    conditions: Condition[];
    defaultTargetNodeId: string | null;
}

export function ConditionNode({ data, selected }: NodeProps<ConditionData>) {
    const conditions = data.conditions || [];

    return (
        <div
            style={{
                background: 'white',
                border: selected ? '2px solid #6366f1' : '1px solid #e2e8f0',
                borderRadius: '12px',
                padding: '16px',
                minWidth: '280px',
                boxShadow: selected
                    ? '0 0 0 2px rgba(99, 102, 241, 0.2)'
                    : '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
            }}
        >
            {/* Input Handle */}
            <Handle
                type="target"
                position={Position.Top}
                style={{
                    background: '#6366f1',
                    width: 12,
                    height: 12,
                    border: '2px solid white',
                }}
            />

            {/* Header */}
            <div
                style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '8px',
                    marginBottom: '12px',
                    paddingBottom: '12px',
                    borderBottom: '1px solid #f1f5f9',
                }}
            >
                <span
                    style={{
                        background: 'linear-gradient(135deg, #f59e0b 0%, #d97706 100%)',
                        padding: '6px 10px',
                        borderRadius: '8px',
                        fontSize: '16px',
                    }}
                >
                    🔀
                </span>
                <div>
                    <div style={{ fontWeight: 600, fontSize: '14px', color: '#1e293b' }}>
                        Condition
                    </div>
                    <div style={{ fontSize: '12px', color: '#64748b' }}>
                        If/Else branching
                    </div>
                </div>
            </div>

            {/* Conditions List */}
            <div style={{ marginBottom: '12px' }}>
                {conditions.length === 0 ? (
                    <div
                        style={{
                            background: '#fef3c7',
                            borderRadius: '8px',
                            padding: '10px',
                            fontSize: '12px',
                            color: '#92400e',
                            textAlign: 'center',
                        }}
                    >
                        No conditions defined
                    </div>
                ) : (
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                        {conditions.map((condition, idx) => (
                            <div
                                key={condition.id}
                                style={{
                                    background: '#fefce8',
                                    borderRadius: '8px',
                                    padding: '8px 10px',
                                    fontSize: '12px',
                                    display: 'flex',
                                    alignItems: 'center',
                                    gap: '4px',
                                }}
                            >
                                <span style={{ color: '#a16207', fontWeight: 500 }}>IF</span>
                                <span
                                    style={{
                                        fontFamily: 'monospace',
                                        color: '#854d0e',
                                        background: '#fef9c3',
                                        padding: '2px 6px',
                                        borderRadius: '4px',
                                    }}
                                >
                                    ${`{${condition.variable}}`}
                                </span>
                                <span style={{ color: '#a16207' }}>{condition.operator}</span>
                                <span style={{ color: '#854d0e', fontWeight: 500 }}>
                                    "{condition.value}"
                                </span>
                            </div>
                        ))}
                    </div>
                )}
            </div>

            {/* Default (Else) Path */}
            <div
                style={{
                    background: '#f1f5f9',
                    borderRadius: '8px',
                    padding: '8px 10px',
                    fontSize: '12px',
                    color: '#475569',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '4px',
                }}
            >
                <span style={{ fontWeight: 500 }}>ELSE</span>
                <span>→ {data.defaultTargetNodeId ? 'Connected' : 'Not set'}</span>
            </div>

            {/* Output Handles - One for each condition + default */}
            {conditions.map((condition, idx) => (
                <Handle
                    key={condition.id}
                    type="source"
                    position={Position.Bottom}
                    id={condition.id}
                    style={{
                        left: `${((idx + 1) / (conditions.length + 2)) * 100}%`,
                        background: '#f59e0b',
                        width: 10,
                        height: 10,
                        border: '2px solid white',
                    }}
                />
            ))}

            {/* Default output handle */}
            <Handle
                type="source"
                position={Position.Bottom}
                id="default"
                style={{
                    left: `${((conditions.length + 1) / (conditions.length + 2)) * 100}%`,
                    background: '#94a3b8',
                    width: 10,
                    height: 10,
                    border: '2px solid white',
                }}
            />
        </div>
    );
}

export default ConditionNode;
