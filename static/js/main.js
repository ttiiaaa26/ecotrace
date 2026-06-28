// EcoTrace — Main JavaScript

document.addEventListener('DOMContentLoaded', () => {
  // Auto-hide flash messages
  document.querySelectorAll('.flash').forEach(flash => {
    setTimeout(() => flash.remove(), 5000);
  });

  // Load notification count
  const badge = document.getElementById('notif-count');
  if (badge) {
    fetch('/api/notifications/count')
      .then(r => r.json())
      .then(data => {
        if (data.count > 0) {
          badge.textContent = data.count;
          badge.style.display = 'flex';
        }
      })
      .catch(() => {});
  }

  // Animate progress bars on page load
  document.querySelectorAll('.progress-bar__fill').forEach(bar => {
    const width = bar.style.width;
    bar.style.width = '0%';
    setTimeout(() => { bar.style.width = width; }, 100);
  });

  // Image upload for avatar
  const avatarInput = document.getElementById('avatarInput');
  if (avatarInput) {
    avatarInput.addEventListener('change', async (e) => {
      const file = e.target.files[0];
      if (!file) return;

      const form = new FormData();
      form.append('file', file);

      try {
        const res = await fetch('/api/upload-avatar', { method: 'POST', body: form });
        const data = await res.json();
        if (data.url) {
          const img = document.getElementById('avatarPreview');
          if (img) img.src = data.url;
        }
      } catch (err) {
        console.error('Upload error:', err);
      }
    });
  }
});

// Prevent double form submission
document.querySelectorAll('form').forEach(form => {
  form.addEventListener('submit', function() {
    const btn = this.querySelector('button[type="submit"]');
    if (btn) {
      btn.disabled = true;
      btn.textContent = 'Memproses...';
    }
  });
});
