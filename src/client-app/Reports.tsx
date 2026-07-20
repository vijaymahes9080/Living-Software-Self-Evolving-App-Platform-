import React, { useState, useEffect } from 'react';

export default function Reports() {
  const [loading, setLoading] = useState(true);
  const [data, setData] = useState<any[]>([]);

  useEffect(() => {
    // Log page view
    fetch('http://localhost:3001/api/v1/telemetry/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ type: 'page_view', screen: 'Reports' })
    }).catch(err => console.error(err));

    const startTime = Date.now();

    // Simulate heavy unoptimized API fetch block
    const timer = setTimeout(() => {
      const latency = Date.now() - startTime;
      
      // Log slow performance latency
      fetch('http://localhost:3001/api/v1/telemetry/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          type: 'performance',
          screen: 'Reports',
          details: { latency }
        })
      }).catch(err => console.error(err));

      setData([
        { id: 1, metric: 'Daily Active Users', value: '14,249', trend: '+12%' },
        { id: 2, metric: 'Monthly Recurring Revenue', value: '$84,200', trend: '+8%' },
        { id: 3, metric: 'Customer Acquisition Cost', value: '$45.20', trend: '-3%' },
        { id: 4, metric: 'Churn Rate', value: '2.1%', trend: '-0.4%' }
      ]);
      setLoading(false);
    }, 1200); // 1200ms delay

    return () => clearTimeout(timer);
  }, []);

  return (
    <div style={{ padding: '20px', color: '#fff' }}>
      <h2 style={{ fontSize: '20px', marginBottom: '16px', fontWeight: '600' }}>Platform Reports</h2>
      
      {loading ? (
        <div style={{
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          height: '200px',
          background: 'rgba(255, 255, 255, 0.03)',
          borderRadius: '8px',
          border: '1px dashed rgba(255, 255, 255, 0.1)'
        }}>
          <div className="spinner-classic" style={{
            width: '32px',
            height: '32px',
            borderRadius: '50%',
            border: '3px solid rgba(255, 255, 255, 0.1)',
            borderTopColor: '#3b82f6',
            animation: 'spin 1s linear infinite'
          }} />
          <p style={{ marginTop: '12px', color: '#94a3b8', fontSize: '14px' }}>
            Fetching analytics data from raw logs... (Slow Query)
          </p>
        </div>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
          {data.map(item => (
            <div key={item.id} style={{
              background: 'rgba(255, 255, 255, 0.05)',
              border: '1px solid rgba(255, 255, 255, 0.1)',
              padding: '16px',
              borderRadius: '8px'
            }}>
              <div style={{ color: '#94a3b8', fontSize: '12px', marginBottom: '4px' }}>{item.metric}</div>
              <div style={{ fontSize: '22px', fontWeight: 'bold', display: 'flex', alignItems: 'baseline', gap: '8px' }}>
                {item.value}
                <span style={{ fontSize: '12px', color: item.trend.startsWith('+') ? '#10b981' : '#ef4444' }}>
                  {item.trend}
                </span>
              </div>
            </div>
          ))}
        </div>
      )}

      <div style={{
        marginTop: '20px',
        padding: '12px',
        background: 'rgba(239, 68, 68, 0.1)',
        border: '1px solid rgba(239, 68, 68, 0.2)',
        borderRadius: '6px',
        color: '#f87171',
        fontSize: '12px'
      }}>
        <strong>Unoptimized Sync Loop:</strong> In-memory full table scans running synchronously. Consider caching or query indexing.
      </div>
    </div>
  );
}
