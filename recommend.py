def get_recommendations(electricity, gas, vehicle, public_transport,
                       flights, meat, shopping):
    recommendations = []

    if electricity > 500:
        recommendations.append("⚡ Reduce electricity usage and use LED bulbs and efficient appliances.")
    if gas > 30:
        recommendations.append("🔥 Reduce gas consumption by improving cooking efficiency.")
    if vehicle > 800:
        recommendations.append("🚗 Use public transport, carpooling or cycling for short distances.")
    if public_transport < 50:
        recommendations.append("🚌 Increase public transport usage to reduce vehicle emissions.")
    if flights > 5:
        recommendations.append("✈️ Reduce unnecessary flights and prefer trains for shorter journeys.")
    if meat > 10:
        recommendations.append("🥗 Try adding more plant-based meals during the week.")
    if shopping > 15:
        recommendations.append("🛍️ Reduce unnecessary purchases and reuse products when possible.")

    if not recommendations:
        recommendations.append("🌱 Great job! Your current inputs indicate relatively lower emissions.")

    return recommendations
