import React, { useState } from 'react';
import Reports from './Reports';
import LegacyPortal from './LegacyPortal';
import SubscribeCard from './SubscribeCard';

export default function ClientAppContainer() {
  const [activeTab, setActiveTab] = useState<'reports' | 'legacy'>('reports');

  const handleTabChange = (tab: 'reports' | 'legacy') => {
    setActiveTab(tab);
  };

  return (
    <div style={{
      display: 'flex',
      minHeight: '100vh',
      background: '#0f172a',
      color: '#f8fafc',
      fontFamily: 'system-ui, -apple-system, sans-serif'
    }}>
      {/* Sidebar */}
      <div style={{
        width: '260px',
        background: '#1e293b',
        borderRight: '1px solid #334155',
        display: 'flex',
        flexDirection: 'column',
        padding: '24px 16px'
      }}>
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '8px',
          marginBottom: '32px',
          padding: '0 8px'
        }}>
          <span style={{ fontSize: '20px', fontWeight: 'bold', color: '#6366f1' }}>🌐</span>
          <span style={{ fontSize: '18px', fontWeight: 'bold' }}>Living App E-Com</span>
        </div>

        <nav style={{
          display: 'flex',
          flexDirection: 'column',
          gap: '8px',
          flexGrow: 1
        }}>
          <button 
            onClick={() => handleTabChange('reports')}
            style={{
              background: activeTab === 'reports' ? 'rgba(99, 102, 241, 0.1)' : 'transparent',
              color: activeTab === 'reports' ? '#818cf8' : '#94a3b8',
              border: 'none',
              textAlign: 'left',
              padding: '10px 12px',
              borderRadius: '6px',
              cursor: 'pointer',
              fontWeight: activeTab === 'reports' ? '600' : 'normal',
              fontSize: '13px',
              transition: 'all 0.2s',
              borderLeft: activeTab === 'reports' ? '2px solid #6366f1' : '2px solid transparent'
            }}
          >
            📊 Platform Reports
          </button>

          <button 
            onClick={() => handleTabChange('legacy')}
            style={{
              background: activeTab === 'legacy' ? 'rgba(239, 68, 68, 0.08)' : 'transparent',
              color: activeTab === 'legacy' ? '#f87171' : '#f87171',
              border: 'none',
              textAlign: 'left',
              padding: '10px 12px',
              borderRadius: '6px',
              cursor: 'pointer',
              fontWeight: activeTab === 'legacy' ? '600' : 'normal',
              fontSize: '13px',
              transition: 'all 0.2s',
              borderLeft: '2px solid rgba(239, 68, 68, 0.3)'
            }}
          >
            Legacy Portal
          </button>
        </nav>

        {/* Subscribe Card at bottom of Sidebar */}
        <SubscribeCard />
      </div>

      {/* Main Content Area */}
      <div style={{
        flexGrow: 1,
        background: '#0f172a',
        padding: '32px'
      }}>
        {activeTab === 'reports' ? <Reports /> : <LegacyPortal />}
      </div>
    </div>
  );
}
