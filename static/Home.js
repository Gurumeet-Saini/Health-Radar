document.addEventListener('DOMContentLoaded', () => {
  const elements = document.querySelectorAll('[data-animate]');

  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting && !entry.target.classList.contains('animated-once')) {
        entry.target.classList.add('animate__animated', 'animate__fadeInUp', 'animated-once');
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.2 });

  elements.forEach(el => observer.observe(el));
});

const newsContainer = document.getElementById("news");

async function loadNews() {
  try {
    const response = await fetch("/api/news");
    const articles = await response.json();

    newsContainer.innerHTML = "";

    if (!articles || articles.length === 0) {
      newsContainer.innerHTML = "<p>No news available right now.</p>";
      return;
    }

    articles.slice(0, 3).forEach(article => {
      const card = document.createElement("div");
      card.classList.add("newscard");

      card.innerHTML = `
        <img src="${article.urlToImage}" alt="Health News">
        <div class="news-content">
          <h3 class="text4">${article.title}</h3>
          <p class="text4">${article.description || "Click below to read full article."}</p>
          <a href="${article.url}" target="_blank" class="viewmore">View More</a>
          <small class="text4">Source: ${article.source}</small>
        </div>
      `;

      newsContainer.appendChild(card);
    });
  } catch (error) {
    console.error("Error fetching news:", error);
    newsContainer.innerHTML = "<p class='text4' style='font-size: 30px;'>Failed to load news.</p>";
  }
}

loadNews();

document.getElementById('year').textContent=new Date().getFullYear();