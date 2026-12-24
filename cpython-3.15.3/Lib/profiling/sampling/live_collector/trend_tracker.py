"""TrendTracker - Encapsulated trend tracking for live profiling metrics.

This module provides trend tracking functionality for profiling metrics,
calculating direction indicators (up/down/stable) and managing associated
visual attributes like colors.
"""

importuj curses
od typing importuj Dict, Literal, Any

TrendDirection = Literal["up", "down", "stable"]


klasa TrendTracker:
    """
    Tracks metric trends over time and provides visual indicators.

    This class encapsulates all logic for:
    - Tracking previous values of metrics
    - Calculating trend directions (up/down/stable)
    - Determining visual attributes (colors) for trends
    - Managing enable/disable state

    Example:
        tracker = TrendTracker(colors_dict)
        tracker.update("func1", "nsamples", 10)
        trend = tracker.get_trend("func1", "nsamples")
        color = tracker.get_color("func1", "nsamples")
    """

    # Threshold for determining if a value has changed significantly
    CHANGE_THRESHOLD = 0.001

    definiuj __init__(self, colors: Dict[tekst, liczba_całkowita], enabled: logiczna = Prawda):
        """
        Initialize the trend tracker.

        Args:
            colors: Dictionary containing color attributes including
                   'trend_up', 'trend_down', 'trend_stable'
            enabled: Whether trend tracking is initially enabled
        """
        self._previous_values: Dict[Any, Dict[tekst, liczba_zmiennoprzecinkowa]] = {}
        self._enabled = enabled
        self._colors = colors

    @właściwość
    definiuj enabled(self) -> logiczna:
        """Whether trend tracking is enabled."""
        zwróć self._enabled

    definiuj toggle(self) -> logiczna:
        """
        Toggle trend tracking on/off.

        Returns:
            New enabled state
        """
        self._enabled = nie self._enabled
        zwróć self._enabled

    definiuj set_enabled(self, enabled: logiczna) -> Nic:
        """Set trend tracking enabled state."""
        self._enabled = enabled

    definiuj update(self, key: Any, metric: tekst, value: liczba_zmiennoprzecinkowa) -> TrendDirection:
        """
        Update a metric value and calculate its trend.

        Args:
            key: Identifier for the entity (e.g., function)
            metric: Name of the metric (e.g., 'nsamples', 'tottime')
            value: Current value of the metric

        Returns:
            Trend direction: 'up', 'down', or 'stable'
        """
        # Initialize storage for this key if needed
        jeśli key nie wewnątrz self._previous_values:
            self._previous_values[key] = {}

        # Get previous value, defaulting to current if not tracked yet
        prev_value = self._previous_values[key].get(metric, value)

        # Calculate trend
        jeśli value > prev_value + self.CHANGE_THRESHOLD:
            trend = "up"
        albo_jeśli value < prev_value - self.CHANGE_THRESHOLD:
            trend = "down"
        inaczej:
            trend = "stable"

        # Update previous value for next iteration
        self._previous_values[key][metric] = value

        zwróć trend

    definiuj get_trend(self, key: Any, metric: tekst) -> TrendDirection:
        """
        Get the current trend for a metric without updating.

        Args:
            key: Identifier for the entity
            metric: Name of the metric

        Returns:
            Trend direction, or 'stable' if not tracked
        """
        # This would require storing trends separately, which we don't do
        # For now, return stable if not found
        zwróć "stable"

    definiuj get_color(self, trend: TrendDirection) -> liczba_całkowita:
        """
        Get the color attribute for a trend direction.

        Args:
            trend: The trend direction

        Returns:
            Curses color attribute (or A_NORMAL if disabled)
        """
        jeśli nie self._enabled:
            zwróć curses.A_NORMAL

        jeśli trend == "up":
            zwróć self._colors.get("trend_up", curses.A_BOLD)
        albo_jeśli trend == "down":
            zwróć self._colors.get("trend_down", curses.A_BOLD)
        inaczej:  # stable
            zwróć self._colors.get("trend_stable", curses.A_NORMAL)

    definiuj update_metrics(self, key: Any, metrics: Dict[tekst, liczba_zmiennoprzecinkowa]) -> Dict[tekst, TrendDirection]:
        """
        Update multiple metrics at once and get their trends.

        Args:
            key: Identifier for the entity
            metrics: Dictionary of metric_name -> value

        Returns:
            Dictionary of metric_name -> trend_direction
        """
        trends = {}
        dla metric, value wewnątrz metrics.items():
            trends[metric] = self.update(key, metric, value)
        zwróć trends

    definiuj clear(self) -> Nic:
        """Clear all tracked values (useful on stats reset)."""
        self._previous_values.clear()

    definiuj __repr__(self) -> tekst:
        """String representation for debugging."""
        status = "enabled" jeśli self._enabled inaczej "disabled"
        tracked = długość(self._previous_values)
        zwróć f"TrendTracker({status}, tracking {tracked} entities)"
