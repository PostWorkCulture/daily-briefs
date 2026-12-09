// Keep the visible calendar focused on explicit ranges only.
if (typeof state !== 'undefined') {
  state.calendarRange = 'todayTomorrow';
}

// If profile data has already loaded before this script runs, redraw immediately.
if (typeof state !== 'undefined' && state.data?.calendar && typeof renderCalendar === 'function') {
  renderCalendar(state.data.calendar);
}

// Milestone birthdays and anniversaries.
if (!document.querySelector('script[data-occasion-milestones]')) {
  const milestoneScript = document.createElement('script');
  milestoneScript.src = 'js/occasion-milestones.js?v=20261209-v7-27';
  milestoneScript.defer = true;
  milestoneScript.dataset.occasionMilestones = '1';
  document.head.appendChild(milestoneScript);
}

// High-quality balloon artwork for birthday cards. Navigation keeps its single code-native balloon.
if (!document.querySelector('script[data-hq-birthday-balloons]')) {
  const balloonScript = document.createElement('script');
  balloonScript.src = 'js/hq-birthday-balloons.js?v=20261209-v7-27';
  balloonScript.defer = true;
  balloonScript.dataset.hqBirthdayBalloons = '1';
  document.head.appendChild(balloonScript);
}
