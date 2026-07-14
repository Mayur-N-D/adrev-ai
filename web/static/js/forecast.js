function currency(value) {
  return (
    "$ " +
    Number(value || 0).toLocaleString("en-US", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    })
  );
}

function moneyCompact(value) {
  const number = Number(value || 0);

  if (number >= 1000000) {
    return `$${(number / 1000000).toFixed(1)}M`;
  }

  if (number >= 1000) {
    return `$${(number / 1000).toFixed(0)}K`;
  }

  return `$${number.toFixed(0)}`;
}

function titleCase(value) {
  return String(value || "").replace(/\b\w/g, (letter) => letter.toUpperCase());
}

function createChart(canvasId, config) {
  const canvas = document.getElementById(canvasId);

  if (!canvas) {
    return null;
  }

  return new Chart(canvas, config);
}

function getChartTheme() {
  const isDark = document.body.classList.contains("dark-mode");

  return {
    isDark,

    text: isDark ? "#cbd5e1" : "#475569",
    heading: isDark ? "#f8fafc" : "#1e293b",
    grid: isDark ? "rgba(148, 163, 184, 0.16)" : "rgba(148, 163, 184, 0.20)",

    tooltipBg: isDark ? "#0f172a" : "#ffffff",
    tooltipText: isDark ? "#f8fafc" : "#0f172a",
    tooltipBorder: isDark ? "#334155" : "#dbeafe",

    revenue: isDark ? "#60a5fa" : "#3b82f6",
    revenueSoft: isDark
      ? "rgba(96, 165, 250, 0.18)"
      : "rgba(59, 130, 246, 0.16)",

    spend: isDark ? "#fb7185" : "#f43f5e",
    spendSoft: isDark ? "rgba(251, 113, 133, 0.18)" : "rgba(244, 63, 94, 0.16)",

    contribution: isDark ? "#818cf8" : "#6366f1",
    contributionSoft: isDark
      ? "rgba(129, 140, 248, 0.18)"
      : "rgba(99, 102, 241, 0.16)",

    roas: isDark ? "#fbbf24" : "#f59e0b",
    roasSoft: isDark ? "rgba(251, 191, 36, 0.16)" : "rgba(245, 158, 11, 0.14)",

    pointBorder: isDark ? "#0f172a" : "#ffffff",
  };
}

function makeVerticalGradient(ctx, chartArea, topColor, bottomColor) {
  const gradient = ctx.createLinearGradient(
    0,
    chartArea.top,
    0,
    chartArea.bottom,
  );

  gradient.addColorStop(0, topColor);
  gradient.addColorStop(1, bottomColor);

  return gradient;
}

const channelRows = Array.isArray(window.channelData) ? window.channelData : [];

const labels = channelRows.map((row) => titleCase(row["Channel"]));

const revenue = channelRows.map((row) => Number(row["Revenue Forecast"] || 0));

const spend = channelRows.map((row) => Number(row["Spend Forecast"] || 0));

const roas = channelRows.map((row) => Number(row["ROAS Forecast"] || 0));

const contribution = channelRows.map((row) =>
  Number(row["Revenue Contribution (%)"] || 0),
);

if (window.dashboardView === "overview") {
  const theme = getChartTheme();

  createChart("overviewRevenueSpendChart", {
    type: "bar",
    data: {
      labels,
      datasets: [
        {
          label: "Forecast Revenue",
          data: revenue,
          borderRadius: 10,
          borderSkipped: false,
          barPercentage: 0.72,
          categoryPercentage: 0.72,

          backgroundColor(context) {
            const { chart } = context;
            const { ctx, chartArea } = chart;

            if (!chartArea) {
              return theme.revenue;
            }

            return makeVerticalGradient(
              ctx,
              chartArea,
              theme.revenue,
              theme.revenueSoft,
            );
          },
        },
        {
          label: "Forecast Spend",
          data: spend,
          borderRadius: 10,
          borderSkipped: false,
          barPercentage: 0.72,
          categoryPercentage: 0.72,

          backgroundColor(context) {
            const { chart } = context;
            const { ctx, chartArea } = chart;

            if (!chartArea) {
              return theme.spend;
            }

            return makeVerticalGradient(
              ctx,
              chartArea,
              theme.spend,
              theme.spendSoft,
            );
          },
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,

      animation: {
        duration: 850,
        easing: "easeOutQuart",
      },

      interaction: {
        mode: "index",
        intersect: false,
      },

      layout: {
        padding: {
          top: 8,
          right: 8,
          left: 4,
          bottom: 0,
        },
      },

      plugins: {
        legend: {
          position: "top",
          labels: {
            color: theme.text,
            usePointStyle: true,
            pointStyle: "rectRounded",
            padding: 18,
            font: {
              size: 12,
              weight: "600",
            },
          },
        },

        tooltip: {
          backgroundColor: theme.tooltipBg,
          titleColor: theme.tooltipText,
          bodyColor: theme.tooltipText,
          borderColor: theme.tooltipBorder,
          borderWidth: 1,
          padding: 12,
          displayColors: true,
          cornerRadius: 10,

          callbacks: {
            label(context) {
              return `${context.dataset.label}: ${currency(context.raw)}`;
            },
          },
        },
      },

      scales: {
        x: {
          grid: {
            display: false,
          },

          border: {
            display: false,
          },

          ticks: {
            color: theme.text,
            font: {
              weight: "600",
            },
          },
        },

        y: {
          beginAtZero: true,

          grid: {
            color: theme.grid,
            drawBorder: false,
          },

          border: {
            display: false,
          },

          ticks: {
            color: theme.text,
            padding: 10,

            callback(value) {
              return moneyCompact(value);
            },
          },
        },
      },
    },
  });

  createChart("overviewContributionRoasChart", {
    data: {
      labels,

      datasets: [
        {
          type: "bar",
          label: "Revenue Contribution (%)",
          data: contribution,
          yAxisID: "yContribution",
          borderRadius: 10,
          borderSkipped: false,
          barPercentage: 0.62,
          categoryPercentage: 0.68,

          backgroundColor(context) {
            const { chart } = context;
            const { ctx, chartArea } = chart;

            if (!chartArea) {
              return theme.contribution;
            }

            return makeVerticalGradient(
              ctx,
              chartArea,
              theme.contribution,
              theme.contributionSoft,
            );
          },
        },
        {
          type: "line",
          label: "ROAS (x)",
          data: roas,
          yAxisID: "yRoas",

          borderColor: theme.roas,
          backgroundColor: theme.roasSoft,

          pointBackgroundColor: theme.roas,
          pointBorderColor: theme.pointBorder,
          pointBorderWidth: 3,
          pointRadius: 5,
          pointHoverRadius: 8,

          borderWidth: 3,
          tension: 0.42,
          fill: true,
        },
      ],
    },

    options: {
      responsive: true,
      maintainAspectRatio: false,

      animation: {
        duration: 900,
        easing: "easeOutQuart",
      },

      interaction: {
        mode: "index",
        intersect: false,
      },

      layout: {
        padding: {
          top: 8,
          right: 8,
          left: 4,
          bottom: 0,
        },
      },

      plugins: {
        legend: {
          position: "top",

          labels: {
            color: theme.text,
            usePointStyle: true,
            pointStyle: "rectRounded",
            padding: 18,

            font: {
              size: 12,
              weight: "600",
            },
          },
        },

        tooltip: {
          backgroundColor: theme.tooltipBg,
          titleColor: theme.tooltipText,
          bodyColor: theme.tooltipText,
          borderColor: theme.tooltipBorder,
          borderWidth: 1,
          padding: 12,
          cornerRadius: 10,

          callbacks: {
            label(context) {
              if (context.dataset.yAxisID === "yContribution") {
                return `Revenue Contribution: ${Number(context.raw).toFixed(
                  1,
                )}%`;
              }

              return `ROAS: ${Number(context.raw).toFixed(2)}x`;
            },
          },
        },
      },

      scales: {
        x: {
          grid: {
            display: false,
          },

          border: {
            display: false,
          },

          ticks: {
            color: theme.text,

            font: {
              weight: "600",
            },
          },
        },

        yContribution: {
          type: "linear",
          position: "left",
          min: 0,
          max: 100,

          grid: {
            color: theme.grid,
            drawBorder: false,
          },

          border: {
            display: false,
          },

          ticks: {
            color: theme.text,
            padding: 10,

            callback(value) {
              return `${value}%`;
            },
          },
        },

        yRoas: {
          type: "linear",
          position: "right",
          beginAtZero: true,

          grid: {
            drawOnChartArea: false,
          },

          border: {
            display: false,
          },

          ticks: {
            color: theme.text,
            padding: 10,

            callback(value) {
              return `${value}x`;
            },
          },
        },
      },
    },
  });
}

if (window.dashboardView === "analysis") {
  const theme = getChartTheme();

  createChart("revenueByChannelChart", {
    type: "bar",

    data: {
      labels,

      datasets: [
        {
          label: "Forecast Revenue",
          data: revenue,
          backgroundColor: theme.revenue,
          borderRadius: 10,
          borderSkipped: false,
        },
      ],
    },

    options: {
      responsive: true,
      maintainAspectRatio: false,

      plugins: {
        legend: {
          labels: {
            color: theme.text,
          },
        },

        tooltip: {
          backgroundColor: theme.tooltipBg,
          titleColor: theme.tooltipText,
          bodyColor: theme.tooltipText,
          borderColor: theme.tooltipBorder,
          borderWidth: 1,

          callbacks: {
            label(context) {
              return `${context.dataset.label}: ${currency(context.raw)}`;
            },
          },
        },
      },

      scales: {
        x: {
          ticks: {
            color: theme.text,
          },

          grid: {
            display: false,
          },
        },

        y: {
          ticks: {
            color: theme.text,

            callback(value) {
              return moneyCompact(value);
            },
          },

          grid: {
            color: theme.grid,
          },
        },
      },
    },
  });

  createChart("spendByChannelChart", {
    type: "bar",

    data: {
      labels,

      datasets: [
        {
          label: "Forecast Spend",
          data: spend,
          backgroundColor: theme.spend,
          borderRadius: 10,
          borderSkipped: false,
        },
      ],
    },

    options: {
      responsive: true,
      maintainAspectRatio: false,

      plugins: {
        legend: {
          labels: {
            color: theme.text,
          },
        },

        tooltip: {
          backgroundColor: theme.tooltipBg,
          titleColor: theme.tooltipText,
          bodyColor: theme.tooltipText,
          borderColor: theme.tooltipBorder,
          borderWidth: 1,

          callbacks: {
            label(context) {
              return `${context.dataset.label}: ${currency(context.raw)}`;
            },
          },
        },
      },

      scales: {
        x: {
          ticks: {
            color: theme.text,
          },

          grid: {
            display: false,
          },
        },

        y: {
          ticks: {
            color: theme.text,

            callback(value) {
              return moneyCompact(value);
            },
          },

          grid: {
            color: theme.grid,
          },
        },
      },
    },
  });

  createChart("roasChart", {
    type: "bar",

    data: {
      labels,

      datasets: [
        {
          label: "ROAS (x)",
          data: roas,
          backgroundColor: theme.roas,
          borderRadius: 10,
          borderSkipped: false,
        },
      ],
    },

    options: {
      responsive: true,
      maintainAspectRatio: false,

      plugins: {
        legend: {
          labels: {
            color: theme.text,
          },
        },

        tooltip: {
          backgroundColor: theme.tooltipBg,
          titleColor: theme.tooltipText,
          bodyColor: theme.tooltipText,
          borderColor: theme.tooltipBorder,
          borderWidth: 1,

          callbacks: {
            label(context) {
              return `ROAS: ${Number(context.raw).toFixed(2)}x`;
            },
          },
        },
      },

      scales: {
        x: {
          ticks: {
            color: theme.text,
          },

          grid: {
            display: false,
          },
        },

        y: {
          beginAtZero: true,

          title: {
            display: true,
            text: "ROAS (x)",
            color: theme.text,
          },

          ticks: {
            color: theme.text,

            callback(value) {
              return `${value}x`;
            },
          },

          grid: {
            color: theme.grid,
          },
        },
      },
    },
  });

  createChart("contributionChart", {
    type: "doughnut",

    data: {
      labels,

      datasets: [
        {
          label: "Revenue Contribution (%)",
          data: contribution,
          backgroundColor: [
            theme.contribution,
            theme.revenue,
            theme.roas,
            theme.spend,
          ],
          borderColor: theme.isDark ? "#1e293b" : "#ffffff",
          borderWidth: 4,
          hoverOffset: 10,
        },
      ],
    },

    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: "68%",

      plugins: {
        legend: {
          position: "bottom",

          labels: {
            color: theme.text,
            padding: 16,
            usePointStyle: true,
            pointStyle: "circle",
          },
        },

        tooltip: {
          backgroundColor: theme.tooltipBg,
          titleColor: theme.tooltipText,
          bodyColor: theme.tooltipText,
          borderColor: theme.tooltipBorder,
          borderWidth: 1,

          callbacks: {
            label(context) {
              return `${context.label}: ${Number(context.raw).toFixed(1)}%`;
            },
          },
        },
      },
    },
  });

  const comparison = window.comparisonData || {
    labels: [],
    revenue: [],
  };

  createChart("horizonComparisonChart", {
    type: "line",

    data: {
      labels: comparison.labels,

      datasets: [
        {
          label: "Portfolio Revenue Forecast",
          data: comparison.revenue,
          borderColor: theme.revenue,
          backgroundColor: theme.revenueSoft,
          pointBackgroundColor: theme.revenue,
          pointBorderColor: theme.pointBorder,
          pointBorderWidth: 2,
          pointRadius: 4,
          pointHoverRadius: 7,
          borderWidth: 3,
          tension: 0.38,
          fill: true,
        },
      ],
    },

    options: {
      responsive: true,
      maintainAspectRatio: false,

      plugins: {
        legend: {
          labels: {
            color: theme.text,
          },
        },

        tooltip: {
          backgroundColor: theme.tooltipBg,
          titleColor: theme.tooltipText,
          bodyColor: theme.tooltipText,
          borderColor: theme.tooltipBorder,
          borderWidth: 1,

          callbacks: {
            label(context) {
              return `${context.dataset.label}: ${currency(context.raw)}`;
            },
          },
        },
      },

      scales: {
        x: {
          ticks: {
            color: theme.text,
          },

          grid: {
            display: false,
          },
        },

        y: {
          ticks: {
            color: theme.text,

            callback(value) {
              return moneyCompact(value);
            },
          },

          grid: {
            color: theme.grid,
          },
        },
      },
    },
  });
}

function applyLogContributionBars() {
  const bars = document.querySelectorAll(".contribution-bar--log");

  const values = Array.from(bars).map((bar) =>
    Number(bar.dataset.contribution || 0),
  );

  const maxValue = Math.max(...values, 1);

  bars.forEach((bar) => {
    const value = Number(bar.dataset.contribution || 0);

    /*
      Logarithmic visual scale:
      - Keeps 0 at 0%
      - Makes small channels visible
      - Keeps the largest channel at 100%
    */
    const logWidth =
      value > 0 ? (Math.log10(value + 1) / Math.log10(maxValue + 1)) * 100 : 0;

    const visibleWidth = Math.max(value > 0 ? 8 : 0, logWidth);

    bar.querySelector("span").style.width = `${visibleWidth}%`;
  });
}

document.addEventListener("DOMContentLoaded", applyLogContributionBars);
