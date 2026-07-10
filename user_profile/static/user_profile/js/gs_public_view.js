document.addEventListener('DOMContentLoaded', () => {
  // === 1. Profile Picture Modal (Click to enlarge) ===
  const profileImg = document.querySelector('.profile-img');

  if (profileImg) {
    profileImg.style.cursor = 'pointer';
    profileImg.title = 'Click to view larger';

    profileImg.addEventListener('click', () => {
      const modal = document.createElement('div');
      modal.className = 'profile-modal';

      modal.innerHTML = `
        <div class="modal-backdrop"></div>
        <div class="modal-content">
          <button class="close-btn" aria-label="Close">&times;</button>
          <img src="${profileImg.src}" alt="Large version of the profile picture">
        </div>
      `;

      document.body.appendChild(modal);
      document.body.style.overflow = 'hidden';

      const closeModal = () => {
        modal.remove();
        document.body.style.overflow = '';
        document.removeEventListener('keydown', handleEsc);
      };

      modal.querySelector('.close-btn').addEventListener('click', closeModal);
      modal.querySelector('.modal-backdrop').addEventListener('click', closeModal);

      // Close with Escape key
      const handleEsc = (e) => {
        if (e.key === 'Escape') {
          closeModal();
        }
      };

      document.addEventListener('keydown', handleEsc);
    });
  }

  // === 2. Message button loading feedback ===
  const messageBtn = document.querySelector('.my-message-btn');

  if (messageBtn) {
    messageBtn.addEventListener('click', function () {
      const originalHTML = messageBtn.innerHTML;

      messageBtn.innerHTML = `
        <span style="display:inline-flex; align-items:center; gap:8px;">
          <span style="width:16px;height:16px;border:2px solid #fff;border-top-color:transparent;border-radius:50%;animation:spin 0.7s linear infinite;"></span>
          Opening chat...
        </span>
      `;

      // Prevent multiple clicks
      messageBtn.disabled = true;

      // Add spinner animation once
      if (!document.getElementById('spin-style')) {
        const style = document.createElement('style');
        style.id = 'spin-style';
        style.textContent = `
          @keyframes spin {
            to {
              transform: rotate(360deg);
            }
          }
        `;
        document.head.appendChild(style);
      }

      // If the page doesn't navigate after a while,
      // restore the button automatically.
      setTimeout(() => {
        messageBtn.innerHTML = originalHTML;
        messageBtn.disabled = false;
      }, 3000);
    });
  }
});