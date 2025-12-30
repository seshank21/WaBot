'use client';

import React, { useState } from 'react';

interface NodePaletteProps {
    onAddNode: (type: string, position: { x: number; y: number }) => void;
}

const NODE_TYPES = [
    {
        type: 'sendMessage',
        label: 'Send Message',
        icon: '💬',
        description: 'Send text, image, or video',
        color: '#3b82f6',
    },
    {
        type: 'collectInput',
        label: 'Collect Input',
        icon: '✏️',
        description: 'Wait for user reply',
        color: '#8b5cf6',
    },
    {
        type: 'condition',
        label: 'Condition',
        icon: '🔀',
        description: 'If/Else branching',
        color: '#f59e0b',
    },
    {
        type: 'apiTrigger',
        label: 'API Trigger',
        icon: '⚡',
        description: 'External actions',
        color: '#10b981',
    },
];

export function NodePalette({ onAddNode }: NodePaletteProps) {
    const [isExpanded, setIsExpanded] = useState(true);

    const handleDragStart = (e: React.DragEvent, nodeType: string) => {
        e.dataTransfer.setData('application/reactflow', nodeType);
        e.dataTransfer.effectAllowed = 'move';
    };

    const handleClick = (nodeType: string) => {
        // Add node at a default position
        onAddNode(nodeType, { x: 250, y: 200 });
    };

    return (
        <div
            style={{
                background: 'white',
                borderRadius: '16px',
                boxShadow: '0 10px 25px -5px rgba(0, 0, 0, 0.1)',
                overflow: 'hidden',
                width: isExpanded ? '220px' : '48px',
                transition: 'width 0.2s ease',
            }}
        >
            {/* Header */}
            <div
                style={{
                    background: 'linear-gradient(135deg, #6366f1 0%, #4f46e5 100%)',
                    padding: '12px 16px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    cursor: 'pointer',
                }}
                onClick={() => setIsExpanded(!isExpanded)}
            >
                {isExpanded && (
                    <span style={{ color: 'white', fontWeight: 600, fontSize: '14px' }}>
                        Add Nodes
                    </span>
                )}
                <span style={{ color: 'white', fontSize: '16px' }}>
                    {isExpanded ? '◀' : '▶'}
                </span>
            </div>

            {/* Node List */}
            {isExpanded && (
                <div style={{ padding: '12px' }}>
                    {NODE_TYPES.map((node) => (
                        <div
                            key={node.type}
                            draggable
                            onDragStart={(e) => handleDragStart(e, node.type)}
                            onClick={() => handleClick(node.type)}
                            style={{
                                display: 'flex',
                                alignItems: 'center',
                                gap: '10px',
                                padding: '10px 12px',
                                marginBottom: '8px',
                                background: '#f8fafc',
                                borderRadius: '10px',
                                cursor: 'grab',
                                transition: 'all 0.15s ease',
                                border: '1px solid transparent',
                            }}
                            onMouseEnter={(e) => {
                                e.currentTarget.style.background = '#f1f5f9';
                                e.currentTarget.style.borderColor = node.color;
                                e.currentTarget.style.transform = 'translateX(4px)';
                            }}
                            onMouseLeave={(e) => {
                                e.currentTarget.style.background = '#f8fafc';
                                e.currentTarget.style.borderColor = 'transparent';
                                e.currentTarget.style.transform = 'translateX(0)';
                            }}
                        >
                            <span
                                style={{
                                    background: `linear-gradient(135deg, ${node.color} 0%, ${node.color}cc 100%)`,
                                    padding: '6px',
                                    borderRadius: '8px',
                                    fontSize: '14px',
                                    width: '32px',
                                    height: '32px',
                                    display: 'flex',
                                    alignItems: 'center',
                                    justifyContent: 'center',
                                }}
                            >
                                {node.icon}
                            </span>
                            <div>
                                <div style={{ fontWeight: 500, fontSize: '13px', color: '#1e293b' }}>
                                    {node.label}
                                </div>
                                <div style={{ fontSize: '11px', color: '#64748b' }}>
                                    {node.description}
                                </div>
                            </div>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
}

export default NodePalette;
