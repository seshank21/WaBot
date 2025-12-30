'use client';

import React from 'react';
import { Handle, Position, NodeProps } from 'reactflow';

interface CollectInputData {
    variableName: string;
    prompt?: string;
    validation?: {
        type: 'text' | 'number' | 'email' | 'phone' | 'date';
        pattern?: string;
    };
    timeout: number;
    timeoutAction: 'end' | 'retry' | 'goto';
    timeoutTargetNodeId?: string;
}

export function CollectInputNode({ data, selected }: NodeProps<CollectInputData>) {
    return (
        <div
            style={{
                background: 'white',
                border: selected ? '2px solid #6366f1' : '1px solid #e2e8f0',
                borderRadius: '12px',
                padding: '16px',
                minWidth: '240px',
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
                        background: 'linear-gradient(135deg, #8b5cf6 0%, #6d28d9 100%)',
                        padding: '6px 10px',
                        borderRadius: '8px',
                        fontSize: '16px',
                    }}
                >
                    ✏️
                </span>
                <div>
                    <div style={{ fontWeight: 600, fontSize: '14px', color: '#1e293b' }}>
                        Collect Input
                    </div>
                    <div style={{ fontSize: '12px', color: '#64748b' }}>
                        Wait for user reply
                    </div>
                </div>
            </div>

            {/* Variable Info */}
            <div
                style={{
                    background: '#faf5ff',
                    borderRadius: '8px',
                    padding: '10px',
                    marginBottom: '8px',
                }}
            >
                <div style={{ fontSize: '11px', color: '#7c3aed', marginBottom: '4px' }}>
                    SAVE TO VARIABLE
                </div>
                <div
                    style={{
                        fontFamily: 'monospace',
                        fontSize: '13px',
                        color: '#5b21b6',
                        fontWeight: 500,
                    }}
                >
                    ${`{${data.variableName || 'user_input'}}`}
                </div>
            </div>

            {/* Timeout Info */}
            <div style={{ display: 'flex', gap: '8px', fontSize: '12px' }}>
                <span
                    style={{
                        background: '#fef3c7',
                        color: '#92400e',
                        padding: '4px 8px',
                        borderRadius: '6px',
                    }}
                >
                    ⏱️ {data.timeout || 300}s
                </span>
                <span
                    style={{
                        background: '#f1f5f9',
                        color: '#475569',
                        padding: '4px 8px',
                        borderRadius: '6px',
                    }}
                >
                    {data.timeoutAction === 'end'
                        ? '→ End'
                        : data.timeoutAction === 'retry'
                            ? '🔄 Retry'
                            : '↪️ Goto'}
                </span>
            </div>

            {/* Output Handle */}
            <Handle
                type="source"
                position={Position.Bottom}
                style={{
                    background: '#10b981',
                    width: 12,
                    height: 12,
                    border: '2px solid white',
                }}
            />
        </div>
    );
}

export default CollectInputNode;
