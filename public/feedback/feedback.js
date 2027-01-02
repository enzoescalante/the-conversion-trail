// The trail links here with the stop the person is at (?stop=6). Pick it in the list for them.
var stop = new URLSearchParams(location.search).get('stop');
if (/^([1-9]|1[0-4])$/.test(stop || '')) document.getElementById('stop').value = stop;
