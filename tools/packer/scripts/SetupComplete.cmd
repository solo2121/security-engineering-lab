@echo off
sc config WinRM start= auto
net start WinRM
