import socket

class ZVA40:
    def __init__(self, host, port=5025):
        self.s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.s.connect((host, port))

    def __del__(self):
        self.close()

    def send(self, cmd):
        self.s.sendall((cmd + '\n').encode())

    def query(self, cmd):
        self.send(cmd)
        data = b''
        while True:
            chunk = self.s.recv(65536)
            data += chunk
            if data.endswith(b'\n'):
                break
        return data.decode().strip()

    def close(self):
        self.s.close()

    def reset(self):
        '''
        Does a full reset of the ZVA40. 
        This includes a calibration reset (I think).
        '''
        self.send('*RST')

    def set_start_freq(self, freq_hz):
        '''
        Configures the starting frequency of the ZVA40 in Hz.
        '''
        self.send(f'SENS1:FREQ:START {freq_hz}')

    def set_stop_freq(self, freq_hz):
        '''
        Configures the stop frequency of the ZVA40 in Hz.
        '''
        self.send(f'SENS1:FREQ:STOP {freq_hz}')

    def set_num_points(self, n):
        '''
        Configures the number of data points the ZVA40 records
        per frequency sweep.
        '''
        self.send(f'SENS1:SWE:POIN {n}')

    def set_power(self, dbm):
        '''
        Configures the power of the ZVA40 in dbm.
        '''
        self.send(f'SOUR1:POW {dbm}')

    def sweep(self):
        '''
        Triggers a single frequency sweep.
        Blocks until complete.
        '''
        self.send('INIT1:CONT OFF')
        self.send('INIT1:IMM')
        self.query('*OPC?')

    def set_measurement(self, trace, sparam):
        '''
        Sets the measurement type of the ZVA40.
        e.g. set_measurement('Trc1', 'S11')
        '''
        self.send(f'CALC1:PAR:MEAS "{trace}", "{sparam}"')

    def set_format(self, trace, fmt):
        '''
        Sets the data fromat for a particular trace.
        Possible formats include:
            MLOG - Log magnitude (dB)
            PHAS - Phase (degrees)
            REAL - Real part
            IMAG - Imaginary part
            MLIN - Linear magnitude
            SMIT - Smith chart
            POL  - Polar
        '''
        self.select_trace(trace)
        self.send(f'CALC1:FORM {fmt}')

    def select_trace(self, trace):
        '''
        Selects a particular trace in which data shall be read from.
        '''
        self.send(f'CALC1:PAR:SEL "{trace}"')

    def get_data(self, trace, formatted=True):
        '''
        Reads trace data. 
        formatted=True  returns real values (FDAT)
        formatted=False returns complex pairs (SDAT)
        '''
        self.select_trace(trace)
        fmt = 'FDAT' if formatted else 'SDAT'
        raw = self.query(f'CALC1:DATA? {fmt}')
        values = [float(x) for x in raw.split(',')]
        return values

    def idn(self):
        '''
        Reads ZVA40 identity info.
        '''
        return self.query('*IDN?')

    def get_start_freq(self):
        '''
        Returns the current configured starting frequency.
        '''
        return float(self.query('SENS1:FREQ:START?'))

    def get_stop_freq(self):
        '''
        Returns the current configured stop frequency.
        '''
        return float(self.query('SENS1:FREQ:STOP?'))

    def get_num_points(self):
        '''
        Returns the current configured number of data points.
        '''
        return int(self.query('SENS1:SWE:POIN?'))

    def get_power(self):
        '''
        Returns the current configured power.
        '''
        return float(self.query('SOUR1:POW?'))

    def get_traces(self):
        '''
        Returns a string of all traces and their corresponding measurement.
        e.g. Trc1,S11,Trc2,S21,Trc3,S12,Trc4,S22
        Here, S11 measurements are taken on trace Trc1, etc.
        '''
        return self.query('CALC1:PAR:CAT?')

    def get_measurement(self, trace):
        '''
        Returns the measurement taken on a particular trace.
        e.g. get_measurement('Trc1')
        '''
        return self.query(f'CALC1:PAR:MEAS? "{trace}"')

    def get_format(self, trace):
        '''
        Returns the data format on a particular trace.
        e.g. get_format('Trc1')
        '''
        self.select_trace(trace)
        return self.query('CALC1:FORM?')

    def get_config(self):
        '''
        Prints current ZVA40 configuration to the console.
        '''
        print(f'Start freq : {self.get_start_freq()/1e9:.6f} GHz')
        print(f'Stop freq  : {self.get_stop_freq()/1e9:.6f} GHz')
        print(f'Points     : {self.get_num_points()}')
        print(f'Power      : {self.get_power()} dBm')
        print(f'Traces     : {self.get_traces()}')
