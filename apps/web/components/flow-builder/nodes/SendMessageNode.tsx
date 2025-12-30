'use client';

import React from 'react';
import { Handle, Position, NodeProps } from 'reactflow';

interface SendMessageData {
    messageType: 'text' | 'image' | 'video' | 'document' | 'template';
    content: string;
    mediaUrl?: string;
    quickReplies?: string[];
    caption?: string;
}

export function SendMessageNode({ data, selected }: NodeProps<SendMessageData>) {
    const getIcon = () => {
        switch (data.messageType) {
            case 'image': return '🖼️';
            case 'video': return '🎬';
            case 'document': return '📄';
            case 'template': return '📋';
            default: return '💬';
        }
    };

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
                        background: 'linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%)',
                        padding: '6px 10px',
                        borderRadius: '8px',
                        fontSize: '16px',
                    }}
                >
                    {getIcon()}
                </span>
                <div>
                    <div style={{ fontWeight: 600, fontSize: '14px', color: '#1e293b' }}>
                        Send Message
                    </div>
                    <div style={{ fontSize: '12px', color: '#64748b' }}>
                        {data.messageType || 'Text'}
                    </div>
                </div>
            </div>

            {/* Content Preview */}
            <div
                style={{
                    background: '#f8fafc',
                    borderRadius: '8px',
                    padding: '10px',
                    fontSize: '13px',
                    color: '#475569',
                    maxHeight: '60px',
                    overflow: 'hidden',
                    textOverflow: 'ellipsis',
                }}
            >
                {data.content || 'Enter message content...'}
            </div>

            {/* Quick Replies Preview */}
            {data.quickReplies && data.quickReplies.length > 0 && (
                <div style={{ marginTop: '8px', display: 'flex', gap: '4px', flexWrap: 'wrap' }}>
                    {data.quickReplies.slice(0, 3).map((reply, idx) => (
                        <span
                            key={idx}
                            style={{
                                background: '#e0f2fe',
                                color: '#0369a1',
                                padding: '4px 8px',
                                borderRadius: '12px',
                                fontSize: '11px',
                            }}
                        >
                            {reply}
                        </span>
                    ))}
                </div>
            )}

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

export default SendMessageNode;
