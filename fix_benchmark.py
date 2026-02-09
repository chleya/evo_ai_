import codecs
f = codecs.open('evo_edge_tools/benchmark.py', 'r', 'utf-8')
c = f.read()
f.close()
c = c.replace('self.device', 'self.config.device')
f = codecs.open('evo_edge_tools/benchmark.py', 'w', 'utf-8')
f.write(c)
f.close()
print('Fixed all self.device -> self.config.device')
