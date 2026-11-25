document.addEventListener("DOMContentLoaded", function() {
    // 1. Pilih semua elemen panel termasuk kartu galeri untuk diberi efek zoom saat scroll
    const panels = document.querySelectorAll('.history-box, .gallery-card, .section-title');
    
    panels.forEach(panel => {
        panel.classList.add('panel-zoom-anim');
    });

    const observerOptions = {
        root: null, 
        rootMargin: '0px 0px -30px 0px', 
        threshold: 0.1 
    };

    const observer = new IntersectionObserver((entries, observer) => {
        entries.forEach((entry) => {
            if (entry.isIntersecting) {
                entry.target.classList.add('is-visible');
            } else {
                entry.target.classList.remove('is-visible');
            }
        });
    }, observerOptions);

    // Daftarkan panel ke observer
    panels.forEach(panel => observer.observe(panel));
});