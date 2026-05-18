import matplotlib
matplotlib.use('Agg')  # must be before importing pyplot
import matplotlib.pyplot as plt
import numpy as np

from ZVA40 import ZVA40



def main():
    vna = ZVA40('169.254.158.173')

    print('\nProgram started...\n')

    # request some VNA info to show connection is setup correctly
    print('Requesting VNA info...\n')
    print(f'VNA returned:   {vna.idn()}\n')

    # print current config to console
    vna.get_config()

    '''
    # reconfigure ZVA40
    vna.set_start_freq(1e6)
    vna.set_stop_freq(40e9)
    vna.set_num_points(201)
    vna.set_power(-10)
    vna.set_measurement('Trc1', 'S11')
    '''

    # store relevant config parameters (for plotting)
    start = vna.get_start_freq()
    stop = vna.get_stop_freq()
    n = vna.get_num_points()
    freqs = np.linspace(start, stop, n)

    # take measurement 
    print('\nPerforming frequency sweep...\n')
    vna.sweep()

    # acquire data
    s11 = vna.get_data('Trc1')  # explicitly S11
    s21 = vna.get_data('Trc2')  # explicitly S21

    # print some data to console
    print(f'Got {len(s11)} S11 points:')
    print(s11[:10]) # last 10 points
    print(f'\nGot {len(s21)} S21 points:')
    print(s21[:10]) # last 10 points

    # plot S21
    plt.figure()
    plt.plot(freqs / 1e9, s21)
    plt.xlabel('Frequency (GHz)')
    plt.ylabel('S21 (dB)')
    plt.title('S21')
    plt.grid(True)
    plt.savefig('../plots/s21.png')
    
    print('\nEnding program...\n')


if __name__ == '__main__':
    main()
