import React, { useEffect } from 'react';

export default function SubscribeCard() {
  useEffect(() => {
    // Record banner view
    fetch('http://localhost:3001/api/v1/telemetry/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ type: 'cta_view', screen: 'SubscribeCard' })
    }).catch(err => console.error(err));
  }, []);

  const handleClick = () => {
    fetch('http://localhost:3001/api/v1/telemetry/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ type: 'cta_click', screen: 'SubscribeCard' })
    }).catch(err => console.error(err));
    alert('Subscribed successfully to basic plan!');
  };

  return (
    <div style={{
      background: '#2d3748',
      border: '1px solid #4a5568',
      borderRadius: '6px',
      padding: '12px',
      marginTop: 'auto',
      textAlign: 'center',
      color: '#fff'
    }}>
      <h4 style={{ fontSize: '13px', margin: '0 0 6px 0', fontWeight: 'bold' }}>Upgrade to Premium</h4>
      <p style={{ fontSize: '11px', color: '#cbd5e0', margin: '0 0 8px 0' }}>Get unlimited analytics access</p>
      <button 
        onClick={handleClick}
        style={{
          width: '100%',
          background: '#3182ce',
          color: '#fff',
          border: 'none',
          padding: '6px 12px',
          borderRadius: '4px',
          fontSize: '11px',
          cursor: 'pointer',
          fontWeight: '600'
        }}
      >
        Subscribe Now
      </button>
    </div>
  );
}
