import os

class FileAssembler:
    @staticmethod
    def assemble(segment_files, output_file):
        with open(output_file, 'wb') as outfile:
            for segment_file in sorted(segment_files):
                with open(segment_file, 'rb') as infile:
                    outfile.write(infile.read())
                os.remove(segment_file)
