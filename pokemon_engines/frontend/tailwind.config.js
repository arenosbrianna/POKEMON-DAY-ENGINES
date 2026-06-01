/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        pokemon: {
          primary: '#FFC107',
          secondary: '#3B4CCA',
          fire: '#FB542B',
          water: '#3399FF',
          grass: '#78C850',
          electric: '#FFCC33',
          ice: '#99D8D8',
          fighting: '#BB5544',
          poison: '#AA5599',
          ground: '#DDBB55',
          flying: '#7788EE',
          psychic: '#FF55FF',
          bug: '#AABB22',
          rock: '#BBAA66',
          ghost: '#705898',
          dragon: '#7766EE',
          dark: '#705848',
          steel: '#AAAABB',
          fairy: '#EE99EE',
        },
      },
      animation: {
        fadeIn: 'fadeIn 0.3s ease-in',
        slideIn: 'slideIn 0.3s ease-in',
      },
      keyframes: {
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        slideIn: {
          '0%': { transform: 'translateY(-10px)', opacity: '0' },
          '100%': { transform: 'translateY(0)', opacity: '1' },
        },
      },
    },
  },
  plugins: [],
}
