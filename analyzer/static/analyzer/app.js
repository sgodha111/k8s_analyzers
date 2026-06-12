const fileInput = document.querySelector('.file-input');
const dropZone = document.querySelector('.drop-zone');
const fileName = document.querySelector('[data-file-name]');

if (fileInput && dropZone && fileName) {
    fileInput.addEventListener('change', () => {
        const selected = fileInput.files && fileInput.files[0];
        fileName.textContent = selected ? selected.name : 'Any file type, up to 25 MB';
    });

    ['dragenter', 'dragover'].forEach((eventName) => {
        dropZone.addEventListener(eventName, (event) => {
            event.preventDefault();
            dropZone.classList.add('is-active');
        });
    });

    ['dragleave', 'drop'].forEach((eventName) => {
        dropZone.addEventListener(eventName, () => {
            dropZone.classList.remove('is-active');
        });
    });
}
