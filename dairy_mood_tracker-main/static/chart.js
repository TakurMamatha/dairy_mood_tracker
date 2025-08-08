const moodLabels = JSON.parse(document.getElementById("moodLabelsData").textContent);
const moodCounts = JSON.parse(document.getElementById("moodCountsData").textContent);

const ctx = document.getElementById('moodChart').getContext('2d');
const moodChart = new Chart(ctx, {
  type: 'bar',
  data: {
    labels: moodLabels,
    datasets: [{
      label: '# of Moods',
      data: moodCounts,
      backgroundColor: [
        '#4CAF50', '#F44336', '#FF9800', '#2196F3', '#9C27B0'
      ],
      borderRadius: 5,
      borderWidth: 1
    }]
  },
  options: {
    responsive: true,
    scales: {
      y: {
        beginAtZero: true,
        ticks: { stepSize: 1 }
      }
    }
  }
});
