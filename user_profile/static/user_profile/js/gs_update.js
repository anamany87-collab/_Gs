document.addEventListener('DOMContentLoaded', function() {
    const profilePicContainer = document.querySelector('.profile-picture');
    const fileInput = document.querySelector('input[type="file"]');

    if (!profilePicContainer || !fileInput) return;

    profilePicContainer.addEventListener('click', () => fileInput.click());

    fileInput.addEventListener('change', function() {
        if (this.files && this.files[0]) {
            const reader = new FileReader();
            reader.onload = e => {
                profilePicContainer.innerHTML = `
                    <img src="${e.target.result}" 
                         alt="Preview" 
                         width="150" height="150"
                         style="border-radius: 50%; object-fit: cover;">
                `;
            };
            reader.readAsDataURL(this.files[0]);
        }
    });
});