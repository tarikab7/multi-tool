fetch("http://127.0.0.1:8000/api/settings")
  .then(response => response.json())
  .then(data => console.log(data));
