// Public presentation only. Answers and scoring stay in the database.
export const quizzes = {
  christmas: {
    playable: true,
    image: 'christmas/yo.webp',
    title: ['Tähden jäljillä', 'Following the Star'],
    subtitle: ['Koko perheen jouluvisa', 'A family Christmas quiz'],
    story: ['Joulukertomus', 'The Christmas story'],
    description: [
      'Seuraa joulun tapahtumia enkelin viestistä Egyptiin asti.',
      'Follow the Christmas story from the angel’s message to the journey to Egypt.',
    ],
    closing: ['Hyvää joulua kaikille!', 'Merry Christmas, everyone!'],
    questions: 15,
    minutes: 30,
    sections: [
      [3, 'Lupaus lapsesta', 'A promised child'],
      [5, 'Lapsi syntyy', 'The birth of Jesus'],
      [9, 'Paimenet kedolla', 'Shepherds in the fields'],
      [10, 'Temppelissä', 'At the temple'],
      [14, 'Idän tietäjät', 'Wise men from the East'],
      [15, 'Matka turvaan', 'The journey to safety'],
    ],
  },
  easter: {
    playable: false,
    image: 'easter.webp',
    title: ['Hän ei ole täällä', 'He Is Not Here'],
    description: [
      'Kulje Jeesuksen mukana Jerusalemiin ja löydä pääsiäisaamun ilo.',
      'Journey with Jesus to Jerusalem and discover the joy of Easter morning.',
    ],
    questions: 15,
    minutes: 30,
  },
}
