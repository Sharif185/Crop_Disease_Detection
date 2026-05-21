document.addEventListener('DOMContentLoaded', function() {
    const images = [
        "{% static 'images/backgrounds/bg1.jpg' %}",
        "{% static 'images/backgrounds/bg2.jpg' %}",
        "{% static 'images/backgrounds/bg3.jpg' %}",
        "{% static 'images/backgrounds/bg4.jpg' %}"
    ];
    
    const heroSlides = document.getElementById('heroSlides');
    let currentIndex = 0;
    
    // Preload images
    function preloadImages() {
        images.forEach(img => {
            new Image().src = img;
        });
    }
    
    // Create slide elements
    function createSlides() {
        images.forEach((img, index) => {
            const slide = document.createElement('div');
            slide.className = `hero-slide ${index === 0 ? 'active' : ''}`;
            slide.style.backgroundImage = `url(${img})`;
            heroSlides.appendChild(slide);
        });
    }
    
    // Transition to next slide
    function nextSlide() {
        const slides = document.querySelectorAll('.hero-slide');
        slides[currentIndex].classList.remove('active');
        
        currentIndex = (currentIndex + 1) % slides.length;
        slides[currentIndex].classList.add('active');
    }
    
    // Initialize
    preloadImages();
    createSlides();
    
    // Start slideshow
    setInterval(nextSlide, 5000); // Change every 5 seconds
});