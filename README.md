# MetaTrader 5 on a Linux server, without a screen

Compile an Expert Advisor, run a backtest, keep a robot running, and use MetaTrader 5 from Python, on a plain Ubuntu server. No desktop, no VNC, no Docker.

| | |
|---|---|
| `mt5-compile MyRobot.mq5` | compiles with MetaEditor, prints its errors, ends with 0 only when the `.ex5` is there |
| `mt5-backtest job.ini` | runs one Strategy Tester job, puts the report beside the job file, prints the main numbers |
| `mt5-start start.ini` | keeps one terminal running, for systemd (`mt5.service` is included) |
| `mt5-look picture.png` | takes a picture of the invisible screen |
| `mt5-python robot.py` | runs a Python script that uses the MetaTrader5 package, which does not exist for Linux |
| `mt5-python --bridge` | the same package for Linux's own Python, your script unchanged |

Tried on Ubuntu 24.04, Wine 11.0 from WineHQ, MetaTrader 5 build 6230, 2 cores, 2 GB of memory.

## Install

Wine 11 from [WineHQ](https://gitlab.winehq.org/wine/wine/-/wikis/Debian-Ubuntu) (newer MetaTrader builds stop with ["A debugger has been found"](https://joshautomated.com/help/mt5-a-debugger-has-been-found) on anything older), then:

```bash
sudo apt install xvfb git python3-pip
git clone https://github.com/joshautomated/mt5-headless-linux
```

Copy the folder of an installed MetaTrader 5 from your own computer. You do not need the installer on the server.

```bash
scp -r "C:\Program Files\MetaTrader 5" you@your-server:/opt/mt5
export MT5_HOME=/opt/mt5
```

## Compile

```bash
./mt5-compile MyRobot.mq5
```

```
MyRobot.mq5(425,12) : error 143: illegal use of 'void' type
MyRobot.mq5(426,3) : error 155: comma expected
Result: 6 errors, 1 warnings
NOT BUILT
```

What the messages mean: [63 MQL5 errors, each with the broken line and the repair](https://joshautomated.com/mql5-errors).

## Backtest

```bash
cp example.ini job.ini && chmod 600 job.ini     # your demo account goes in here
./mt5-backtest job.ini
```

```
History Quality: 98%
Bars: 6169
Total Net Profit: -1 047.38
Equity Drawdown Maximal: 1 179.43 (11.73%)
Profit Factor: 0.49
Total Trades: 60
OK job.htm
```

`Model=1` (1 minute OHLC) is the quick test, and it can be far too kind. [One free robot turned $10,000 into $8,219,119, $26,436 or $5,214](https://joshautomated.com/help/1-minute-ohlc-or-real-ticks), and only this number was different.

## Python

`pip install MetaTrader5` finds nothing on Linux, because the package is made for Windows only. So the script runs in a Windows Python beside the terminal. The first call puts it there, without an installer.

```bash
./mt5-start start.ini &          # the terminal has to be open and signed in
./mt5-python robot.py
./mt5-python --add scipy         # more packages
```

Your script needs packages that Wine does not like? Then use Linux's own Python and the bridge:

```bash
./mt5-python --bridge &
export PYTHONPATH=$PWD/linux-python
python3 robot.py                 # import MetaTrader5 as mt5 stays as it is
```

25 small scripts went through it, from candles into pandas to a trailing stop: [the scripts, and what they printed](https://joshautomated.com/mt5-python-code). One price took 14 ms instead of 9, 50,000 candles 1.5 seconds.

The bridge listens on this machine only and asks for the key in `~/.mt5-bridge`. It never sends an order twice. `linux-python/MetaTrader5.py` is our own small file with the same name, not the package of MetaQuotes.

Step by step: [MetaTrader 5 and Python on Linux](https://joshautomated.com/help/mt5-python-on-linux)

## Good to know

* One folder, one terminal. For a robot and a backtest at the same time, copy the folder.
* The tester remembers the last settings of every robot and uses them again without a word. `mt5-backtest` puts that file aside when your job names no `ExpertParameters=`.
* MetaEditor's exit code tells you nothing. Look for the `.ex5`.
* Logs and reports are UTF-16: `iconv -f UTF-16 -t UTF-8 file | grep ...`
* The tester signs in before every test, even when all prices are on the disk. Without a connection it waits and says nothing.
* An idle terminal took about 200 MB here, a test over six years between 0.6 and 2 GB. Add swap on a small server.
* A job or start file holds your password: `chmod 600`, and begin with a demo account.

The long version, with the questions people ask: [joshautomated.com/help/mt5-on-a-linux-server](https://joshautomated.com/help/mt5-on-a-linux-server)

## Licence

MIT. MetaTrader 5 is software by MetaQuotes and Wine is a separate project; neither is part of this repository. A backtest replays the past and does not forecast results. Trading carries a high risk of loss.
