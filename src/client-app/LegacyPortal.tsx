import React, { useEffect } from 'react';

export default function LegacyPortal() {
  useEffect(() => {
    // Record page view for legacy portal
    fetch('http://localhost:3001/api/v1/telemetry/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ type: 'page_view', screen: 'LegacyPortal' })
    }).catch(err => console.error(err));
  }, []);

  return (
    <div style={{ padding: '20px', color: '#fff' }}>
      <h2 style={{ fontSize: '20px', marginBottom: '12px', fontWeight: '600' }}>Legacy System Admin</h2>
      <p style={{ color: '#94a3b8', fontSize: '14px', marginBottom: '20px' }}>
        This module is used to query old archived transaction logs. Data formatting uses raw serializing engines.
      </p>

      <div style={{
        background: 'rgba(239, 68, 68, 0.05)',
        border: '1px dashed rgba(239, 68, 68, 0.2)',
        padding: '16px',
        borderRadius: '8px',
        color: '#f87171',
        fontSize: '13px'
      }}>
        <strong>Deprecated Screen Warning:</strong> Telemetry registers extremely low engagement for this path. Removing this screen from main menu links is suggested to streamline user navigation.
      </div>
    </div>
  );
}
