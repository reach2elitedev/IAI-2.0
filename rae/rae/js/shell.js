/* ===================================================================
   RAE — shared app shell (rail + topbar)
   Include this on every page, then call RAE.mount('page-key', {title, desc})
   =================================================================== */

const RAE = (() => {

  const ICONS = {
    dashboard: '<path d="M3 13h7V3H3v10Zm0 8h7v-6H3v6Zm11 0h7V11h-7v10Zm0-18v6h7V3h-7Z"/>',
    crm:       '<path d="M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8Zm-7 8a7 7 0 0 1 14 0"/>',
    leads:     '<path d="M17 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>',
    employees: '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
    finance:   '<path d="M12 1v22M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/>',
    documents: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8l-6-6Z"/><path d="M14 2v6h6M9 13h6M9 17h6"/>',
    reports:   '<path d="M3 3v18h18"/><path d="M7 15l4-5 3 3 5-7"/>',
    calendar:  '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
    aichat:    '<path d="M21 11.5a8.38 8.38 0 0 1-8.6 8.4 8.5 8.5 0 0 1-4-1L3 20l1.2-5.5A8.4 8.4 0 1 1 21 11.5Z"/>',
    settings:  '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.9l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.9-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1-1.6 1.7 1.7 0 0 0-1.9.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.9 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1 1.7 1.7 0 0 0-.3-1.9l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.9.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.9-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.9V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1Z"/>',
    admin:     '<path d="M12 2 3 6v6c0 5 3.8 8.7 9 10 5.2-1.3 9-5 9-10V6l-9-4Z"/><path d="m9 12 2 2 4-4"/>',
    search:    '<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/>',
    bell:      '<path d="M18 8a6 6 0 1 0-12 0c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.7 21a2 2 0 0 1-3.4 0"/>',
    menu:      '<path d="M3 6h18M3 12h18M3 18h18"/>',
    plus:      '<path d="M12 5v14M5 12h14"/>',
  };

  function icon(name){ return `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${ICONS[name]||''}</svg>`; }

  const NAV = [
    { section: 'Overview', items: [
      { key: 'dashboard', label: 'Executive Dashboard', href: 'dashboard.html', icon: 'dashboard' },
      { key: 'aichat',    label: 'RAE Chat',            href: 'ai-chat.html',  icon: 'aichat' },
    ]},
    { section: 'Revenue', items: [
      { key: 'crm',       label: 'CRM',       href: 'crm.html',       icon: 'crm' },
      { key: 'leads',     label: 'Leads',     href: 'leads.html',     icon: 'leads' },
      { key: 'finance',   label: 'Finance',   href: 'finance.html',   icon: 'finance' },
    ]},
    { section: 'Organization', items: [
      { key: 'employees', label: 'Employees', href: 'employees.html', icon: 'employees' },
      { key: 'documents', label: 'Documents', href: 'documents.html', icon: 'documents' },
      { key: 'calendar',  label: 'Calendar',  href: 'calendar.html',  icon: 'calendar' },
      { key: 'reports',   label: 'Reports',   href: 'reports.html',   icon: 'reports' },
    ]},
    { section: 'System', items: [
      { key: 'settings',  label: 'Settings',      href: 'settings.html', icon: 'settings' },
      { key: 'admin',     label: 'Admin & Billing',href: 'admin.html',    icon: 'admin' },
    ]},
  ];

  function railHTML(active){
    const sections = NAV.map(sec => `
      <div class="rail-section-label">${sec.section}</div>
      ${sec.items.map(it => `
        <a href="${it.href}" class="${it.key===active?'active':''}">
          ${icon(it.icon)}<span>${it.label}</span>
        </a>`).join('')}
    `).join('');

    return `
      <div class="rail-brand">
        <div class="mark">R</div>
        <div>
          <div class="word">RAE</div>
          <div class="sub">Executive AI OS</div>
        </div>
      </div>
      <nav class="rail-nav">${sections}</nav>
      <div class="rail-foot">
        <div class="avatar">EM</div>
        <div class="who">
          <div class="name">Elena Marsh</div>
          <div class="role">Chief Executive</div>
        </div>
      </div>
    `;
  }

  function topbarHTML(title){
    return `
      <button class="rail-toggle" id="railToggle" aria-label="Toggle navigation">${icon('menu')}</button>
      <div class="command">
        ${icon('search')}
        <input type="text" placeholder="Ask RAE — try 'summarize contracts expiring in 90 days'" />
        <kbd>⌘K</kbd>
      </div>
      <div class="topbar-right">
        <button class="icon-btn" aria-label="Notifications">${icon('bell')}<span class="dot-badge"></span></button>
        <div class="avatar-sm">EM</div>
      </div>
    `;
  }

  function mount(active, opts = {}){
    document.addEventListener('DOMContentLoaded', () => {
      const app = document.querySelector('.app');
      const railMount = document.getElementById('rail-mount');
      const topbarMount = document.getElementById('topbar-mount');
      if (railMount) railMount.innerHTML = railHTML(active);
      if (topbarMount) topbarMount.innerHTML = topbarHTML(opts.title || '');

      const toggle = document.getElementById('railToggle');
      if (toggle && app){
        toggle.addEventListener('click', () => {
          if (window.innerWidth <= 880){ app.classList.toggle('rail-open'); }
          else { app.classList.toggle('rail-collapsed'); }
        });
      }
    });
  }

  return { mount, icon };
})();
