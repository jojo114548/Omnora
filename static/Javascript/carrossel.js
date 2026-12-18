

document.addEventListener('DOMContentLoaded', function () {
    const track = document.getElementById('eventosCarousel');
    const dotsContainer = document.getElementById('eventosDots');

    if (!track || !dotsContainer) return;

    const cards = Array.from(track.querySelectorAll('.event-card'));

    if (cards.length === 0) return;

    const intervalTime = 4000;
    let autoplayTimer = null;
    let currentIndex = 0;

    cards.forEach((_, i) => {
        const dot = document.createElement('span');

        if (i === 0) dot.classList.add('active');

        dot.addEventListener('click', () => goToSlide(i));
        dotsContainer.appendChild(dot);
    });

    const dots = Array.from(dotsContainer.children);

    function getCardWidth() {
        const style = window.getComputedStyle(track);
        const gap = parseFloat(style.gap) || 20;

        return cards[0].getBoundingClientRect().width + gap;
    }

    function updateActiveDot() {
        const cardWidth = getCardWidth();
        const index = Math.round(track.scrollLeft / cardWidth);

        currentIndex = Math.min(index, cards.length - 1);

        dots.forEach((d, i) => {
            d.classList.toggle('active', i === currentIndex);
        });
    }

    function goToSlide(index) {
        const cardWidth = getCardWidth();

        track.scrollTo({
            left: cardWidth * index,
            behavior: 'smooth'
        });

        currentIndex = index;
        updateActiveDot();
    }

    function nextSlide() {
        const maxScroll = track.scrollWidth - track.clientWidth;

        if (track.scrollLeft >= maxScroll - 5) {
            track.scrollTo({
                left: 0,
                behavior: 'smooth'
            });

            currentIndex = 0;
        } else {
            goToSlide(currentIndex + 1);
        }
    }

    function startAutoplay() {
        stopAutoplay();
        autoplayTimer = setInterval(nextSlide, intervalTime);
    }

    function stopAutoplay() {
        if (autoplayTimer) clearInterval(autoplayTimer);
    }

    let scrollDebounce;

    track.addEventListener('scroll', () => {
        clearTimeout(scrollDebounce);
        scrollDebounce = setTimeout(updateActiveDot, 100);
    });

    track.addEventListener('mouseenter', stopAutoplay);
    track.addEventListener('mouseleave', startAutoplay);
    track.addEventListener('touchstart', stopAutoplay);
    track.addEventListener('touchend', () => {
        setTimeout(startAutoplay, intervalTime);
    });

    startAutoplay();
});

