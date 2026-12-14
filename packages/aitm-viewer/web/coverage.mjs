import {readFileSync} from 'node:fs';
const {total, covered} = JSON.parse(readFileSync('coverage/coverage-summary.json')).total.lines;
if (!(total > 0 && covered * 10 >= total * 9)) throw Error('Below 90% line coverage');
