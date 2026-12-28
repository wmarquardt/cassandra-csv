import csv
import os
import re


class CassandraCsv:
    filename = ""
    clean_filename = ""
    output_dir = ""
    create_subfolder = False

    def __validate(self, vls):
        if not os.path.isdir(vls["output_dir"]):
            return (False, "You must set an output directory")

        return (True, "ok")

    @classmethod
    def export(
        cls,
        result,
        max_file_size=0,
        output_dir=None,
        filename="output",
        separator=",",
        with_header=True,
        create_subfolder=False,
    ):
        validate, reason = me.__validate(locals())

        if not validate:
            raise ValueError(reason)

        # prepare filename.
        filename = re.sub(r"\.csv$", "", filename)
        me.clean_filename = filename
        if max_file_size:
            filename += """_%(partition)s"""
        me.file_pool = 0  # set counter to 0 when call export
        me.max_file_size = max_file_size
        me.output_dir = output_dir
        me.filename = filename
        me.separator = separator
        me.create_subfolder = create_subfolder
        colnames = result.column_names
        header = list(colnames) if with_header else None
        write_list = [header] if header else []

        for row in result:
            write_list.append(list(row))
            if max_file_size and len(write_list) >= max_file_size:
                me.__write(write_list)
                write_list = [header] if header else []

        if write_list and write_list != [header]:
            me.__write(write_list)

    def __write(self, to_file):
        self.file_pool += 1
        _path = self.output_dir
        if self.create_subfolder:
            _path = os.path.join(_path, self.clean_filename)
            os.makedirs(_path, exist_ok=True)

        if self.max_file_size:
            _file = os.path.join(
                _path, f"{self.filename % {'partition': self.file_pool}}.csv"
            )
        else:
            _file = os.path.join(_path, f"{self.filename}.csv")

        with open(_file, "w", newline="", encoding="utf-8") as csvFile:
            writer = csv.writer(csvFile, delimiter=self.separator)
            writer.writerows(to_file)

        csvFile.close()
        return _file


# create a class instance
me = CassandraCsv()
