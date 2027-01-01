// A page that holds nothing but Twitch's own player, for a desktop game that has no web address of its own (Twitch's player needs one).
// It stores nothing and sends nothing; the player itself connects to Twitch.
const channel = new URLSearchParams(location.search).get('channel') ?? '';

if (/^\w{3,25}$/.test(channel)) {
  const player = document.createElement('iframe');
  player.src = `https://player.twitch.tv/?${new URLSearchParams({ channel, parent: location.hostname })}`;
  player.title = `Live stream of ${channel}`;
  player.allow = 'autoplay; fullscreen';
  document.getElementById('message').replaceWith(player);
}
